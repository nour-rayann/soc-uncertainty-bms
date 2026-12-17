"""Model-based SOC filters on a 2-RC equivalent circuit, each reporting its own SOC variance.

Model (current positive = charging, 1 s steps):
  SOC[k+1] = SOC[k] + I[k] / (3600 * C)
  V1, V2   = RC branches: V[k+1] = a V[k] + R (1 - a) I[k],  a = exp(-1 / tau)
  V        = OCV(SOC) + R0 I + V1 + V2

Filters
  ekf2      : extended Kalman filter, state [SOC, V1, V2]. Its own band: +/- 1.645 sqrt(P_SOC).
  svsf      : smooth variable structure filter (Habibi, Proc. IEEE 95(5), 2007) on the same three
              states. With one voltage measurement for three states, the correction is mapped
              through the pseudo-inverse of H: x += pinv(H) (|e_pred| + gamma |e_post_prev|) sat(e_pred / psi).
              This is a simple textbook variant, not the reduced-order formulations in the SVSF literature.
              Covariance is propagated with the gain actually used (Joseph form), following the
              SVSF covariance derivation of Gadsden & Habibi (2013).
  eksvsf    : SVSF with a variable boundary layer: the Kalman gain is used whenever the boundary
              layer at which the SVSF correction equals the Kalman correction is inside the limit psi,
              and the SVSF gain with psi otherwise (after Gadsden & Habibi 2013).
All loops are compiled with numba.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from numba import njit
from scipy.optimize import least_squares

from socdata import DATA

C_REF_AH = 2.78


def ocv_table(temp: str):
    t = pd.read_csv(DATA / "ocv" / f"{temp}.csv")
    s, v = t["soc"].to_numpy(), t["ocv_discharge"].to_numpy()
    s = np.concatenate([[0.0], s])
    v = np.concatenate([[v[0] - (v[1] - v[0])], v])
    return s.astype(np.float64), v.astype(np.float64)


@njit(cache=True)
def _interp(x, xs, ys):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    t = (x - xs[lo]) / (xs[hi] - xs[lo])
    return ys[lo] + t * (ys[hi] - ys[lo])


@njit(cache=True)
def _slope(x, xs, ys):
    a, b = max(x - 0.005, 0.0), min(x + 0.005, 1.0)
    return (_interp(b, xs, ys) - _interp(a, xs, ys)) / (b - a)


@njit(cache=True)
def _simulate(p, I, soc, xs, ys):
    R0, R1, t1, R2, t2 = p
    a1, a2 = np.exp(-1.0 / t1), np.exp(-1.0 / t2)
    v1 = v2 = 0.0
    out = np.empty(len(I))
    for k in range(len(I)):
        if k > 0:
            v1 = a1 * v1 + R1 * (1 - a1) * I[k]
            v2 = a2 * v2 + R2 * (1 - a2) * I[k]
        out[k] = _interp(soc[k], xs, ys) + R0 * I[k] + v1 + v2
    return out


def fit_2rc(df, xs, ys):
    I, V, soc = (df[c].to_numpy(np.float64) for c in ("I", "V", "SOC_data"))
    r = least_squares(lambda p: _simulate(p, I, soc, xs, ys) - V, x0=[0.02, 0.01, 10.0, 0.02, 300.0],
                      bounds=([1e-4, 1e-5, 1.0, 1e-5, 30.0], [0.5, 0.5, 60.0, 0.5, 5000.0]))
    return np.array(r.x), float(np.sqrt(np.mean(r.fun ** 2)))


@njit(cache=True)
def ekf2(I, V, p, xs, ys, soc0, p0, q_soc, q_v, r_v):
    R0, R1, t1, R2, t2 = p
    a1, a2 = np.exp(-1.0 / t1), np.exp(-1.0 / t2)
    x = np.array([soc0, 0.0, 0.0])
    P = np.diag(np.array([p0, 1e-4, 1e-4]))
    A = np.diag(np.array([1.0, a1, a2]))
    Q = np.diag(np.array([q_soc, q_v, q_v]))
    n = len(I)
    m, s = np.empty(n), np.empty(n)
    for k in range(n):
        x[0] += I[k] / (3600.0 * C_REF_AH)
        x[1] = a1 * x[1] + R1 * (1 - a1) * I[k]
        x[2] = a2 * x[2] + R2 * (1 - a2) * I[k]
        P = A @ P @ A.T + Q
        H = np.array([_slope(x[0], xs, ys), 1.0, 1.0])
        S = H @ P @ H + r_v
        K = P @ H / S
        e = V[k] - (_interp(x[0], xs, ys) + R0 * I[k] + x[1] + x[2])
        x = x + K * e
        x[0] = min(max(x[0], 0.0), 1.0)
        IKH = np.eye(3) - np.outer(K, H)
        P = IKH @ P @ IKH.T + np.outer(K, K) * r_v
        m[k], s[k] = x[0], np.sqrt(max(P[0, 0], 0.0))
    return m, s


@njit(cache=True)
def svsf(I, V, p, xs, ys, soc0, p0, q_soc, q_v, r_v, gamma, psi, variable):
    """Full-state SVSF on [SOC, V1, V2] with one voltage measurement: the correction is
    mapped to the states through the pseudo-inverse of H, x += pinv(H) (|e| + gamma |e_post|) sat(e / psi).
    variable=True: EK-SVSF; the Kalman gain is used whenever the boundary layer at which the
    SVSF correction equals the Kalman correction is inside psi.
    Also returns the share of steps that used the SVSF gain (1 for variable=False)."""
    R0, R1, t1, R2, t2 = p
    a1, a2 = np.exp(-1.0 / t1), np.exp(-1.0 / t2)
    x = np.array([soc0, 0.0, 0.0])
    P = np.diag(np.array([p0, 1e-4, 1e-4]))
    A = np.diag(np.array([1.0, a1, a2]))
    Q = np.diag(np.array([q_soc, q_v, q_v]))
    e_post = 0.0
    n, n_svsf = len(I), 0
    m, s = np.empty(n), np.empty(n)
    for k in range(n):
        x[0] += I[k] / (3600.0 * C_REF_AH)
        x[1] = a1 * x[1] + R1 * (1 - a1) * I[k]
        x[2] = a2 * x[2] + R2 * (1 - a2) * I[k]
        P = A @ P @ A.T + Q
        H = np.array([_slope(x[0], xs, ys), 1.0, 1.0])
        e = V[k] - (_interp(x[0], xs, ys) + R0 * I[k] + x[1] + x[2])
        S = H @ P @ H + r_v
        mag = abs(e) + gamma * abs(e_post)
        pinvH = H / (H @ H)
        if abs(e) < 1e-12:
            K = np.zeros(3)
        else:
            use_kf = False
            if variable:
                # SVSF correction size along H equals the Kalman one when psi = mag * S / (H P H)
                psi_opt = mag * S / (H @ P @ H)
                use_kf = psi_opt <= psi
            if use_kf:
                K = P @ H / S
            else:
                n_svsf += 1
                sat = max(-1.0, min(1.0, e / psi))
                K = pinvH * (mag * sat / e)
        x = x + K * e
        x[0] = min(max(x[0], 0.0), 1.0)
        IKH = np.eye(3) - np.outer(K, H)
        P = IKH @ P @ IKH.T + np.outer(K, K) * r_v
        e_post = V[k] - (_interp(x[0], xs, ys) + R0 * I[k] + x[1] + x[2])
        m[k], s[k] = x[0], np.sqrt(max(P[0, 0], 0.0))
    return m, s, n_svsf / n
