"""Model-based baseline: 1-RC EKF with its own uncertainty.

For each temperature: fit R0, R1, tau on Mixed1; choose the voltage-noise setting r_v on
Mixed6 (Mixed2 at 40 degC; RMSE only, from a small grid); then run on Mixed7-8 (Mixed3 at 40 degC; calibration) and on the four
test drive cycles. Every cycle starts from a full charge, so the filter starts at SOC = 1.
Unlike the neural network, the EKF is characterised at every temperature (OCV curve and
ECM parameters), as model-based BMS estimators usually are; it is a reference, not a
shift test. Output: results/preds_ekf.csv.gz
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ekf import OCV, ekf, fit_ecm  # noqa: E402
from socdata import TEMPS, TEST_CYCLES, calib_cycles, cycles, load, to_label, val_cycle  # noqa: E402

SENSOR = "--sensor" in sys.argv  # sensor errors on test drives + unknown start (SOC0 = 0.9)
out, info = [], {}
for temp in TEMPS:
    ocv = OCV(temp)
    params, vrmse = fit_ecm(load(temp, "Mixed1"), ocv)
    val = load(temp, val_cycle(temp))
    grid = {}
    for r_v in [1e-5, 1e-4, 1e-3, 1e-2]:
        m, _ = ekf(val, params, ocv, r_v=r_v)
        grid[r_v] = float(np.sqrt(np.mean((to_label(m) - val["SOC"].to_numpy()) ** 2)))
    r_best = min(grid, key=grid.get)
    info[temp] = {"R0": params[0], "R1": params[1], "tau": params[2], "fit_voltage_rmse_V": vrmse,
                  "r_v": r_best, "val_rmse": grid[r_best]}
    print(temp, {k: round(v, 5) if isinstance(v, float) else v for k, v in info[temp].items()})
    for t, c in cycles([temp], calib_cycles(temp) + TEST_CYCLES):
        noisy = SENSOR and c in TEST_CYCLES
        df = load(t, c, sensor=noisy)
        m, s = ekf(df, params, ocv, r_v=r_best, soc0=0.9 if noisy else 1.0, p0_soc=0.01 if noisy else 1e-4)
        m, s = to_label(m, s)  # filter runs on the 2.78 Ah OCV scale; report on the label scale
        out.append(pd.DataFrame({"temp": t, "cycle": c, "t_s": df["t_s"], "soc": df["SOC"], "pred": m, "sigma": s}))

pd.concat(out).to_csv(ROOT / "results" / f"preds_ekf{'_sensor' if SENSOR else ''}.csv.gz", index=False)
json.dump(info, open(ROOT / "results" / f"ekf_params{'_sensor' if SENSOR else ''}.json", "w"), indent=1)
