"""Better model-based baselines: tuned 2-RC EKF, SVSF and two versions of the EK-SVSF.

Per temperature: fit the 2-RC model on Mixed1; tune each filter's settings on the
early-stopping drive (Mixed6; Mixed2 at 40 degC) by RMSE over a grid, with the biased current
sensor and a wrong start (SOC 0.9), so the filters have something to correct; then run on the calibration and test
drives. Every filter is characterised at every temperature, as model-based BMS estimators
usually are.

  eksvsf   : tuned for RMSE only. It ends up using the Kalman gain almost all the time.
  eksvsfsw : same filter, but only settings that use the SVSF gain in at least 5 % of the
             tuning drive are allowed, so the switching is really exercised.

Test condition (socdata.CONDITIONS): none, --sensor, --flipped or --sensoronly. Calibration
drives always stay clean, and the settings never change with the condition.
Output: results/preds_<filter>[_<condition>].csv.gz, results/filter_settings.json and
results/svsf_gain_share[_<condition>].csv (how often each filter used the SVSF gain)
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from filters import ekf2, fit_2rc, ocv_table, svsf  # noqa: E402
from socdata import CONDITIONS, SENSOR, TEMPS, TEST_CYCLES, calib_cycles, condition, cycles, load, to_label, val_cycle  # noqa: E402

COND = condition(sys.argv)
FAULT, SOC0, P0 = CONDITIONS[COND]
MIN_SVSF_SHARE = 0.05  # eksvsfsw: least share of SVSF-gain steps on the tuning drive
GRIDS = {
    "ekf2": [dict(q_soc=a, q_v=b, r_v=c) for a, b, c in itertools.product([1e-10, 1e-9, 1e-8, 1e-7], [1e-7, 1e-6, 1e-5], [1e-5, 1e-4, 1e-3, 1e-2])],
    "svsf": [dict(gamma=g, psi=s, q_soc=a, r_v=c) for g, s, a, c in itertools.product([0.01, 0.1, 0.5], [0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30], [1e-10, 1e-8], [1e-4, 1e-3, 1e-2])],
    "eksvsf": [dict(gamma=g, psi=s, q_soc=a, r_v=c) for g, s, a, c in itertools.product([0.01, 0.1, 0.5], [0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30], [1e-10, 1e-8], [1e-4, 1e-3, 1e-2])],
    "eksvsfsw": [dict(gamma=g, psi=s, q_soc=a, r_v=c) for g, s, a, c in itertools.product([0.01, 0.1, 0.5], [0.01, 0.02, 0.03, 0.05, 0.1, 0.2, 0.3, 0.5], [1e-10, 1e-8], [1e-4, 1e-3, 1e-2])],
}


def run(name, df, p, xs, ys, cfg, soc0=1.0, p0=1e-4):
    """Returns SOC, sigma (both on the 2.78 Ah scale) and the share of SVSF-gain steps."""
    I, V = df["I"].to_numpy(np.float64), df["V"].to_numpy(np.float64)
    if name == "ekf2":
        return *ekf2(I, V, p, xs, ys, soc0, p0, cfg["q_soc"], cfg["q_v"], cfg["r_v"]), 0.0
    return svsf(I, V, p, xs, ys, soc0, p0, cfg["q_soc"], 1e-5, cfg["r_v"], cfg["gamma"], cfg["psi"], name != "svsf")


settings, out, shares = {}, {k: [] for k in GRIDS}, []
for temp in TEMPS:
    xs, ys = ocv_table(temp)
    p, vrmse = fit_2rc(load(temp, "Mixed1"), xs, ys)
    # Tuned on the early-stopping drive WITH the biased current sensor and a wrong start
    # (SOC 0.9): with clean current and a known start, plain coulomb counting is already
    # perfect on this data, so clean tuning just switches the correction off.
    val = load(temp, val_cycle(temp), sensor=SENSOR)
    settings[temp] = {"R0": p[0], "R1": p[1], "tau1": p[2], "R2": p[3], "tau2": p[4], "fit_voltage_rmse_V": vrmse}
    for name, grid in GRIDS.items():
        scores, used = [], []
        for c in grid:
            m, _, share = run(name, val, p, xs, ys, c, soc0=0.9, p0=0.01)
            ok = name != "eksvsfsw" or share >= MIN_SVSF_SHARE
            scores.append(np.sqrt(np.mean((to_label(m) - val["SOC"].to_numpy()) ** 2)) if ok else np.inf)
            used.append(share)
        k = int(np.argmin(scores))
        best = grid[k]
        settings[temp][name] = {**best, "val_rmse": float(scores[k]), "val_svsf_share": float(used[k])}
        for t, c in cycles([temp], calib_cycles(temp) + TEST_CYCLES):
            test = c in TEST_CYCLES
            df = load(t, c, sensor=FAULT if test else None)
            m, s, share = run(name, df, p, xs, ys, best, soc0=SOC0 if test else 1.0, p0=P0 if test else 1e-4)
            m, s = to_label(m, s)  # OCV scale (2.78 Ah) -> label scale (3.0 Ah)
            out[name].append(pd.DataFrame({"temp": t, "cycle": c, "t_s": df["t_s"], "soc": df["SOC"], "pred": m, "sigma": s}))
            if test and name != "ekf2":
                shares.append({"filter": name, "temp": t, "cycle": c, "n": len(df), "svsf_share": share})
    print(temp, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in settings[temp].items()}, default=str))

suffix = f"_{COND}" if COND else ""
for name, rows in out.items():
    pd.concat(rows).to_csv(ROOT / "results" / f"preds_{name}{suffix}.csv.gz", index=False)
pd.DataFrame(shares).to_csv(ROOT / "results" / f"svsf_gain_share{suffix}.csv", index=False)
json.dump(settings, open(ROOT / "results" / "filter_settings.json", "w"), indent=1, default=float)
