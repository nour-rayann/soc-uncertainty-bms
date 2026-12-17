"""Train an ensemble of the lightweight SOC estimator for one training setting.

Settings
  lab   : trained on -10, 0, 10 and 25 degC (the temperatures in the original test set)
  t25   : trained on 25 degC only (one-temperature lab, to see a large shift)

Cycle-level split at every training temperature (no sample from one drive cycle in two sets):
  Mixed1-5 -> training, Mixed6 -> early stopping, Mixed7-8 -> conformal calibration.
Training recipe follows the original notebook: MSE loss, AdamW lr 1e-3, batch 2048,
exponential LR decay 0.98, early stopping with patience 10, at most 100 epochs.

Already-trained models are skipped, so an interrupted run resumes where it stopped. The repo
ships with trained models, so use --force to really train them again.
Usage: python scripts/train.py lab t25 [--force]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from model import SoCEstimator, n_params  # noqa: E402
from socdata import FEATURES, Scaler, cycles, frame  # noqa: E402

SETTINGS = {"lab": ["n10degC", "0degC", "10degC", "25degC"], "t25": ["25degC"]}
TRAIN, VAL = [f"Mixed{i}" for i in range(1, 6)], ["Mixed6"]
SEEDS = [0, 1, 2, 3, 4]
OUT = ROOT / "results" / "models"
torch.set_num_threads(2)


def run(setting: str, seed: int):
    path = OUT / f"{setting}_seed{seed}.pt"
    if path.exists() and "--force" not in sys.argv:
        print("skip (already trained; --force to retrain)", path.name)
        return
    temps = SETTINGS[setting]
    tr, va = frame(cycles(temps, TRAIN)), frame(cycles(temps, VAL))
    scaler = Scaler.official()
    Xtr, ytr = torch.tensor(scaler(tr[FEATURES].to_numpy()), dtype=torch.float32), torch.tensor(tr["SOC"].to_numpy(), dtype=torch.float32)
    Xva, yva = torch.tensor(scaler(va[FEATURES].to_numpy()), dtype=torch.float32), torch.tensor(va["SOC"].to_numpy(), dtype=torch.float32)

    torch.manual_seed(seed)
    np.random.seed(seed)
    model = SoCEstimator()
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.ExponentialLR(opt, gamma=0.98)
    loss_fn = torch.nn.MSELoss()
    best, best_state, wait, t0 = float("inf"), None, 0, time.time()
    for epoch in range(100):
        model.train()
        perm = torch.randperm(len(Xtr))
        for b in range(0, len(Xtr), 2048):
            i = perm[b:b + 2048]
            if len(i) < 2:
                continue
            opt.zero_grad()
            loss = loss_fn(model(Xtr[i]), ytr[i])
            loss.backward()
            opt.step()
        sched.step()
        model.eval()
        with torch.no_grad():
            v = loss_fn(model(Xva), yva).item()
        if v < best:
            best, best_state, wait = v, {k: t.clone() for k, t in model.state_dict().items()}, 0
        else:
            wait += 1
            if wait >= 10:
                break
    OUT.mkdir(parents=True, exist_ok=True)
    torch.save({"state": best_state, "scaler": scaler.state(), "setting": setting, "seed": seed,
                "train_temps": temps, "val_rmse": best ** 0.5, "epochs": epoch + 1, "n_train": len(Xtr)}, path)
    print(f"{path.name}: params {n_params(model)}, epochs {epoch + 1}, val RMSE {100 * best ** 0.5:.2f}% SOC, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    for s in [a for a in sys.argv[1:] if not a.startswith("--")] or list(SETTINGS):
        for seed in SEEDS:
            run(s, seed)
