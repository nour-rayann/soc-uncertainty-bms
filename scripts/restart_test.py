"""What happens if the estimator is switched on in the middle of a drive?

Every recorded drive starts at full charge with empty 500-second averages, so the networks
never saw a start at, say, 60 %. This clears the averages 30, 45 and 60 % of the way through
each test drive and scores the next 500 s, with and without the restart, using the normalized
band from conformal_meta.json. Seen temperatures only.
Output: results/restart_test.csv. Usage: python scripts/restart_test.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from model import SoCEstimator  # noqa: E402
from socdata import FEATURES, TEST_CYCLES, WINDOW_S, cycles, load  # noqa: E402

meta = {m["setting"]: m for m in json.load(open(ROOT / "results" / "conformal_meta.json"))}["lab"]
Q, EPS = meta["q"]["normalized"], meta["eps"]
nets = []
for path in sorted((ROOT / "results" / "models").glob("lab_seed*.pt")):
    ck = torch.load(path, weights_only=False)
    net = SoCEstimator()
    net.load_state_dict(ck["state"])
    nets.append((net.eval(), np.array(ck["scaler"]["lo"]), np.array(ck["scaler"]["hi"])))


def score(df):
    """Signed error and whether the band holds, for every second of df."""
    X = df[FEATURES].to_numpy()
    with torch.no_grad():
        P = np.array([net(torch.tensor((X - lo) / (hi - lo), dtype=torch.float32)).numpy() for net, lo, hi in nets])
    err = P.mean(0) - df["SOC"].to_numpy()
    return err, np.abs(err) <= Q * (P.std(0, ddof=1) + EPS)


rows = []
for temp in meta["train_temps"]:
    res = {"normal": [], "restart": []}
    for t, c in cycles([temp], TEST_CYCLES):
        df = load(t, c)
        for frac in (0.3, 0.45, 0.6):
            k = int(len(df) * frac)
            part = df.iloc[k:k + WINDOW_S].copy()
            res["normal"].append(score(part))
            for a in ("V", "I"):  # the averages start again from nothing
                part[a + "_avg"] = part[a].rolling(WINDOW_S, min_periods=1).mean()
            res["restart"].append(score(part))
    for name, r in res.items():
        err, hit = (np.concatenate(x) for x in zip(*r))
        rows.append({"temp": temp, "case": name, "rmse_pct": 100 * np.sqrt(np.mean(err ** 2)), "coverage": hit.mean(), "n": len(err)})
out = pd.DataFrame(rows)
out.to_csv(ROOT / "results" / "restart_test.csv", index=False)
print(out.round(3).to_string(index=False))
