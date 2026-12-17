"""Run every trained ensemble member on the calibration and test drive cycles at all six
temperatures. Output: results/preds_<setting>.csv.gz with one column per member.
Usage: python scripts/predict.py lab t25 [--sensor | --flipped]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from model import SoCEstimator  # noqa: E402
from socdata import CONDITIONS, FEATURES, TEMPS, TEST_CYCLES, calib_cycles, condition, cycles, load  # noqa: E402

COND = condition(sys.argv)
FAULT = CONDITIONS[COND][0]
for setting in [a for a in sys.argv[1:] if not a.startswith("--")] or ["lab", "t25"]:
    members = sorted((ROOT / "results" / "models").glob(f"{setting}_seed*.pt"))
    nets = []
    for p in members:
        ck = torch.load(p, weights_only=False)
        net = SoCEstimator()
        net.load_state_dict(ck["state"])
        net.eval()
        nets.append((net, np.array(ck["scaler"]["lo"]), np.array(ck["scaler"]["hi"])))
    out = []
    for temp in TEMPS:
        for t, c in cycles([temp], calib_cycles(temp) + TEST_CYCLES):
            # sensor errors only on the test drives; calibration drives stay clean
            df = load(t, c, sensor=FAULT if c in TEST_CYCLES else None)
            X = df[FEATURES].to_numpy()
            row = pd.DataFrame({"temp": t, "cycle": c, "t_s": df["t_s"], "soc": df["SOC"], "T": df["T"]})
            with torch.no_grad():
                for k, (net, lo, hi) in enumerate(nets):
                    row[f"p{k}"] = net(torch.tensor((X - lo) / (hi - lo), dtype=torch.float32)).numpy()
            out.append(row)
    pd.concat(out).to_csv(ROOT / "results" / f"preds_{setting}{'_' + COND if COND else ''}.csv.gz", index=False)
    print(setting, len(nets), "members")
