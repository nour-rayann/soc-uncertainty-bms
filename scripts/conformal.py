"""Conformal prediction intervals for SOC and how they hold up under temperature shift.

Target: 90% intervals (alpha = 0.1). Calibration uses whole drive cycles (Mixed7-8) that
were never used for training or early stopping. Methods
  split      : ensemble mean +/- q, q = conformal quantile of |error| on calibration cycles
               from the training temperatures only
  ens_gauss  : ensemble mean +/- 1.645 * ensemble spread (no calibration)
  normalized : ensemble mean +/- q * (spread + eps); score |error| / (spread + eps),
               eps = median spread on the calibration cycles
  per_temp   : like split, but q from the calibration drives (Mixed7-8; Mixed3 at 40 degC) at the SAME temperature as the
               test cycle (needs extra drive cycles at every temperature, including the
               unseen ones; an upper reference, not a deployable method without that data)
For each model-based filter (ekf = basic 1-RC EKF, ekf2 = tuned 2-RC EKF, svsf,
eksvsf, eksvsfsw = EK-SVSF tuned so that it really switches):
<filter>_self (+/- 1.645 sigma from its own covariance), <filter>_normalized (score
|error| / sigma, calibrated like normalized) and <filter>_per_temp.

Coverage of time-series samples is not exchangeable in the strict sense; the guarantee
only holds if calibration and test drive cycles are exchangeable as cycles. Reported per
temperature: RMSE, coverage, mean half-width, longest uncovered stretch (seconds).
Usage: python scripts/conformal.py lab t25
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from socdata import TEMPS, TEST_CYCLES  # noqa: E402

ALPHA, Z90 = 0.1, 1.6449
SEEN = ["n10degC", "0degC", "10degC", "25degC"]
FILTERS = ["ekf", "ekf2", "svsf", "eksvsf", "eksvsfsw"]
TRAIN_TEMPS = {"lab": SEEN, "t25": ["25degC"], **{f: SEEN for f in FILTERS}}


def qhat(scores):
    s = np.sort(np.asarray(scores))
    n = len(s)
    return s[min(n - 1, int(np.ceil((n + 1) * (1 - ALPHA))) - 1)]


def longest_run(miss: np.ndarray) -> int:
    best = cur = 0
    for m in miss:
        cur = cur + 1 if m else 0
        best = max(best, cur)
    return best


def summarize(df, half, name):
    rows = []
    for temp in TEMPS:
        d = df[df["temp"] == temp]
        h = half[d.index]
        err = d["mean"] - d["soc"]
        miss = np.abs(err) > h
        runs = [longest_run(miss[d["cycle"] == c].to_numpy()) for c in d["cycle"].unique()]
        cyc_cov = [1 - miss[d["cycle"] == c].mean() for c in d["cycle"].unique()]
        rows.append({"method": name, "temp": temp, "n_cycles": d["cycle"].nunique(), "rmse_pct": 100 * np.sqrt(np.mean(err ** 2)),
                     "max_err_pct": 100 * np.abs(err).max(), "coverage": 1 - miss.mean(), "min_cycle_coverage": min(cyc_cov),
                     "half_width_pct": 100 * h.mean(), "longest_miss_s": max(runs)})
    return rows


def analyse(setting):
    base = setting.split("_")[0]
    path = ROOT / "results" / f"preds_{setting}.csv.gz"
    if not path.exists():
        sys.exit(f"{path.name} is missing: run predict.py, ekf_baseline.py and filters_baseline.py for every condition first (see README, Reproduce)")
    df = pd.read_csv(path)
    if base in FILTERS:
        df["mean"], df["spread"] = df["pred"], df["sigma"].clip(lower=1e-9)
    else:
        P = df[[c for c in df.columns if c.startswith("p")]].to_numpy()
        df["mean"], df["spread"] = P.mean(1), P.std(1, ddof=1)
    df = df.reset_index(drop=True)
    df["absres"] = (df["mean"] - df["soc"]).abs()
    is_test = df["cycle"].isin(TEST_CYCLES)
    cal = df[~is_test & df["temp"].isin(TRAIN_TEMPS[base])]
    test = df[is_test]
    rows, q = [], {}
    eps = float(cal["spread"].median()) if base not in FILTERS else 0.0
    q["split"] = qhat(cal["absres"])
    q["normalized"] = qhat(cal["absres"] / (cal["spread"] + eps))
    half = {}
    pre = base + "_" if base in FILTERS else ""
    if base not in FILTERS:
        half["split"] = pd.Series(q["split"], index=df.index)
        half["ens_gauss"] = Z90 * df["spread"]
    else:
        half["self"] = Z90 * df["spread"]
    half["normalized"] = q["normalized"] * (df["spread"] + eps)
    qt = {}
    for t in TEMPS:
        c = df[(~is_test) & (df["temp"] == t)]
        qt[t] = qhat(c["absres"] / c["spread"]) if base in FILTERS else qhat(c["absres"])
    if base in FILTERS:
        half["per_temp"] = df["temp"].map(qt) * df["spread"]
    else:
        half["per_temp"] = df["temp"].map(qt)
    for name, h in half.items():
        rows += summarize(test, h, pre + name)
    res = pd.DataFrame(rows)
    res.insert(0, "setting", setting)
    meta = {"setting": setting, "train_temps": TRAIN_TEMPS[base], "n_cal_samples": len(cal), "eps": eps,
            "q": {k: float(v) for k, v in q.items()}, "q_per_temp": {k: float(v) for k, v in qt.items()},
            "mean_spread_by_temp": test.groupby("temp")["spread"].mean().to_dict()}
    return res, meta


if __name__ == "__main__":
    allres, metas = [], []
    for s in sys.argv[1:] or ["lab", "t25", "lab_sensor", "lab_flipped"] + [f + c for f in FILTERS for c in ("", "_sensor", "_flipped", "_sensoronly")]:
        r, m = analyse(s)
        allres.append(r)
        metas.append(m)
    res = pd.concat(allres)
    res.to_csv(ROOT / "results" / "conformal_results.csv", index=False)
    json.dump(metas, open(ROOT / "results" / "conformal_meta.json", "w"), indent=1)
    pd.set_option("display.width", 220)
    print(res.round(3).to_string(index=False))
    print(json.dumps(metas, indent=1))
