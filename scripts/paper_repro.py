"""Reproduce the paper's setting on the official prepared McMaster files.

The Mendeley archive (doi:10.17632/cp3473x7xv.3) ships the dataset the FNN SOC papers used,
already prepared by MARC: 1 Hz, inputs normalised with fixed min/max, 500-sample moving
averages of normalised V and I, SOC = 1 + Ah / 3.0 Ah, charges cropped so SOC is continuous.
  Train: TRAIN_LGHG2@n10degC_to_25degC_Norm_5Inputs.mat (669,956 s, -10 to 25 degC)
  Test : 01..04_TEST_LGHG2@<temp>_Norm_(05_Inputs).mat (-10, 0, 10, 25 degC)
The archive's "Validation" folder holds the -10 degC test file itself, so early stopping
here uses the last 10 % of each temperature block of the training file instead.

With --val-on-test, early stopping uses that Validation file (the -10 degC test set), as the
archive's folder layout suggests; this lets the test set pick the stopping epoch, so it is
reported only to show how much that choice matters.

Model and recipe as in scripts/train.py. Models are saved and skipped on rerun.
Usage: python scripts/paper_repro.py <path to LGHG2@n10C_to_25degC folder> [--val-on-test]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import scipy.io as sio
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from model import SoCEstimator  # noqa: E402

torch.set_num_threads(2)
PREP = Path(sys.argv[1])
VAL_ON_TEST = "--val-on-test" in sys.argv
OUT = ROOT / "results" / ("paper_repro_valtest" if VAL_ON_TEST else "paper_repro")
OUT.mkdir(parents=True, exist_ok=True)
TESTS = {"n10degC": "01_TEST_LGHG2@n10degC", "0degC": "02_TEST_LGHG2@0degC", "10degC": "03_TEST_LGHG2@10degC", "25degC": "04_TEST_LGHG2@25degC"}


def load(path):
    d = sio.loadmat(path)
    return d["X"].T.astype(np.float32), d["Y"].ravel().astype(np.float32)


X, Y = load(PREP / "Train" / "TRAIN_LGHG2@n10degC_to_25degC_Norm_5Inputs.mat")
# temperature blocks of the training file (normalised temperature steps between blocks)
edges = [0] + list(np.where(np.abs(np.diff(X[:, 2])) > 0.15)[0] + 1) + [len(X)]
is_val = np.zeros(len(X), bool)
for a, b in zip(edges[:-1], edges[1:]):
    is_val[b - (b - a) // 10:b] = True
tests = {t: load(PREP / "Test" / f"{f}_Norm_(05_Inputs).mat") for t, f in TESTS.items()}
if VAL_ON_TEST:
    is_val[:] = False
    Xva, yva = (torch.tensor(a) for a in load(PREP / "Validation" / "01_TEST_LGHG2@n10degC_Norm_(05_Inputs).mat"))
else:
    Xva, yva = torch.tensor(X[is_val]), torch.tensor(Y[is_val])
Xtr, ytr = torch.tensor(X[~is_val]), torch.tensor(Y[~is_val])


def train(seed):
    path = OUT / f"seed{seed}.pt"
    if path.exists():
        return torch.load(path, weights_only=False)
    torch.manual_seed(seed)
    model = SoCEstimator()
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.ExponentialLR(opt, gamma=0.98)
    loss_fn = torch.nn.MSELoss()
    best, state, wait, t0 = float("inf"), None, 0, time.time()
    for epoch in range(100):
        model.train()
        perm = torch.randperm(len(Xtr))
        for b in range(0, len(Xtr), 2048):
            i = perm[b:b + 2048]
            if len(i) < 2:
                continue
            opt.zero_grad()
            loss_fn(model(Xtr[i]), ytr[i]).backward()
            opt.step()
        sched.step()
        model.eval()
        with torch.no_grad():
            v = loss_fn(model(Xva), yva).item()
        if v < best:
            best, state, wait = v, {k: t.clone() for k, t in model.state_dict().items()}, 0
        else:
            wait += 1
            if wait >= 10:
                break
    ck = {"state": state, "val_rmse": best ** 0.5, "epochs": epoch + 1, "seconds": time.time() - t0}
    torch.save(ck, path)
    print(f"seed {seed}: {epoch + 1} epochs, val RMSE {100 * best ** 0.5:.2f} %, {time.time() - t0:.0f} s", flush=True)
    return ck


preds = {t: [] for t in tests}
for seed in range(5):
    ck = train(seed)
    net = SoCEstimator()
    net.load_state_dict(ck["state"])
    net.eval()
    with torch.no_grad():
        for t, (Xt, _) in tests.items():
            preds[t].append(net(torch.tensor(Xt)).numpy())

res = {"n_train": int(len(Xtr)), "n_val": int(len(Xva)), "per_temp": {}, "pooled": {}}
err_all = {k: [] for k in ["single", "ensemble"]}
for t, (_, yt) in tests.items():
    P = np.array(preds[t])
    single = [float(100 * np.sqrt(np.mean((p - yt) ** 2))) for p in P]
    ens = P.mean(0) - yt
    res["per_temp"][t] = {"single_rmse": single, "ensemble_rmse": float(100 * np.sqrt(np.mean(ens ** 2))),
                          "ensemble_mae": float(100 * np.mean(np.abs(ens))), "ensemble_max": float(100 * np.abs(ens).max())}
    err_all["single"].append(P - yt)
    err_all["ensemble"].append(ens)
S = np.concatenate(err_all["single"], axis=1)
E = np.concatenate(err_all["ensemble"])
res["pooled"] = {"single_rmse": [float(100 * np.sqrt(np.mean(s ** 2))) for s in S],
                 "single_mae": [float(100 * np.mean(np.abs(s))) for s in S],
                 "ensemble_rmse": float(100 * np.sqrt(np.mean(E ** 2))), "ensemble_mae": float(100 * np.mean(np.abs(E)))}
json.dump(res, open(ROOT / "results" / ("paper_repro_valtest.json" if VAL_ON_TEST else "paper_repro.json"), "w"), indent=1)
print(json.dumps(res["pooled"], indent=1))
for t, r in res["per_temp"].items():
    print(t, "ensemble RMSE %.2f %%, single %s" % (r["ensemble_rmse"], [round(x, 2) for x in r["single_rmse"]]))
