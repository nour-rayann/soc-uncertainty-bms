"""A textbook 1-RC equivalent-circuit EKF for SOC (after Plett, J. Power Sources 134, 2004).

State x = [SOC, V1]. Terminal voltage V = OCV(SOC) + R0*I + V1 (current positive = charge),
dV1/dt = -V1/tau + I*R1/tau. R0, R1 and tau are fitted per temperature by least squares
on one training drive cycle (Mixed1) using the measured SOC; the OCV curve is the C/20
discharge curve at that temperature. The filter reports its own 1-sigma SOC uncertainty
sqrt(P[0,0]), which is what this project checks for coverage.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from socdata import DATA

C_REF_AH = 2.78  # capacity behind the OCV curves' SOC axis (C/20 discharge at 25 degC); the label uses 3.0 Ah, see socdata.to_label


class OCV:
    def __init__(self, temp: str):
        t = pd.read_csv(DATA / "ocv" / f"{temp}.csv")
        self.s, self.v = t["soc"].to_numpy(), t["ocv_discharge"].to_numpy()
        self.s = np.concatenate([[0.0], self.s])
        self.v = np.concatenate([[self.v[0] - (self.v[1] - self.v[0])], self.v])

    def __call__(self, soc):
        return np.interp(soc, self.s, self.v)

    def slope(self, soc, h=0.005):
        return (self(min(soc + h, 1.0)) - self(max(soc - h, 0.0))) / (min(soc + h, 1.0) - max(soc - h, 0.0))


def simulate(params, I, soc, ocv, dt=1.0):
    R0, R1, tau = params
    a = np.exp(-dt / tau)
    v1 = np.zeros_like(I)
    for k in range(1, len(I)):
        v1[k] = a * v1[k - 1] + R1 * (1 - a) * I[k]
    return ocv(soc) + R0 * I + v1


def fit_ecm(df: pd.DataFrame, ocv: OCV):
    I, V, soc = df["I"].to_numpy(), df["V"].to_numpy(), df["SOC_data"].to_numpy()
    r = least_squares(lambda p: simulate(p, I, soc, ocv) - V, x0=[0.02, 0.02, 30.0],
                      bounds=([1e-4, 1e-5, 1.0], [0.5, 0.5, 2000.0]))
    rmse = float(np.sqrt(np.mean(r.fun ** 2)))
    return tuple(r.x), rmse


def ekf(df: pd.DataFrame, params, ocv: OCV, soc0=1.0, q_soc=1e-9, q_v1=1e-5, r_v=1e-4, p0_soc=1e-4):
    I, V = df["I"].to_numpy(), df["V"].to_numpy()
    R0, R1, tau = params
    a = np.exp(-1.0 / tau)
    x, P = np.array([soc0, 0.0]), np.diag([p0_soc, 1e-4])
    Q, A = np.diag([q_soc, q_v1]), np.array([[1.0, 0.0], [0.0, a]])
    mean, std = np.empty(len(I)), np.empty(len(I))
    for k in range(len(I)):
        x = np.array([x[0] + I[k] / (3600.0 * C_REF_AH), a * x[1] + R1 * (1 - a) * I[k]])
        P = A @ P @ A.T + Q
        H = np.array([ocv.slope(x[0]), 1.0])
        S = H @ P @ H + r_v
        K = P @ H / S
        x = x + K * (V[k] - (ocv(x[0]) + R0 * I[k] + x[1]))
        x[0] = min(max(x[0], 0.0), 1.0)
        IKH = np.eye(2) - np.outer(K, H)
        P = IKH @ P @ IKH.T + np.outer(K, K) * r_v
        mean[k], std[k] = x[0], np.sqrt(max(P[0, 0], 0.0))
    return mean, std
