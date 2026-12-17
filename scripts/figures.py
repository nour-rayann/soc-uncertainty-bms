"""Figures for the README. Usage: python scripts/figures.py"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from socdata import TEMPS, TEMP_C  # noqa: E402

COL = ["#257de0", "#f47230", "#00b894", "#f2a600"]
MARK = ["o", "s", "^", "D"]
TXT, GRID = "#333333", "#e4e4e4"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TXT, "xtick.color": TXT,
                     "ytick.color": TXT, "axes.spines.top": False, "axes.spines.right": False})
res = pd.read_csv(ROOT / "results" / "conformal_results.csv")
x = np.arange(len(TEMPS))
labels = [f"{TEMP_C[t]} °C" for t in TEMPS]


def coverage_panel(ax, setting, methods, title, shade=True):
    if shade:
        ax.axvspan(-0.5, 0.5, color="#f3f3f3", zorder=0)
        ax.axvspan(4.5, 5.5, color="#f3f3f3", zorder=0)
    ax.axhline(90, color="#777777", lw=1, ls="--", zorder=1, label="90 % target")
    for i, (m, name) in enumerate(methods.items()):
        d = res[(res.setting == setting) & (res.method == m)].set_index("temp").loc[TEMPS]
        ax.plot(x, 100 * d["coverage"], color=COL[i], marker=MARK[i], ms=7, lw=2, label=name, zorder=3,
                markeredgecolor="white", markeredgewidth=1.5)
    ax.set_xticks(x, [f"{l}\n(unseen)" if shade and i in (0, 5) else l for i, l in enumerate(labels)])
    ax.set_ylim(0, 103)
    ax.set_ylabel("Share of seconds inside the band (%)")
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.set_title(title, loc="left", fontsize=11, color=TXT)


fig, ax = plt.subplots(figsize=(8, 4.6))
coverage_panel(ax, "lab", {"split": "Split conformal (one band width)", "ens_gauss": "Ensemble ±1.645σ (no calibration)",
                           "normalized": "Ensemble-normalized conformal", "per_temp": "Calibrated at each temperature"},
               "Neural SOC estimator: does the 90 % band hold?  (trained at −10 to 25 °C)")
ax.legend(frameon=False, fontsize=8, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.2))
fig.tight_layout()
fig.savefig(ROOT / "figures" / "coverage_nn.png", dpi=160)

fig, axs = plt.subplots(1, 3, figsize=(13, 4.4), sharey=True)
for ax, cond, t in [(axs[0], "", "Clean sensors, known start"), (axs[1], "_sensor", "Biased current sensor, start at 90 %"),
                    (axs[2], "_flipped", "Opposite sensor fault, start at 90 %")]:
    # each filter is characterised at every temperature, so nothing is "unseen" here
    ax.axhline(90, color="#777777", lw=1, ls="--", zorder=1, label="90 % target")
    for i, (f, name) in enumerate([("ekf", "Basic 1-RC EKF"), ("ekf2", "Tuned 2-RC EKF"), ("svsf", "SVSF"), ("eksvsf", "EK-SVSF")]):
        d = res[(res.setting == f + cond) & (res.method == f + "_self")].set_index("temp").loc[TEMPS]
        ax.plot(x, 100 * d["coverage"], color=COL[i], marker=MARK[i], ms=7, lw=2, label=name, zorder=3,
                markeredgecolor="white", markeredgewidth=1.5)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 103)
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.set_title(t, loc="left", fontsize=11, color=TXT)
axs[0].set_ylabel("Share of seconds inside the filter's own 90 % band (%)")
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, frameon=False, fontsize=8, loc="lower center", ncol=5)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(ROOT / "figures" / "coverage_filters.png", dpi=160)

# trace: US06 at -20 degC (unseen temperature)
p = pd.read_csv(ROOT / "results" / "preds_lab.csv.gz")
d = p[(p.temp == "n20degC") & (p.cycle == "US06")].copy()
P = d[[c for c in d.columns if c.startswith("p")]].to_numpy()
mean, spread = P.mean(1), P.std(1, ddof=1)
import json  # noqa: E402
meta = {m["setting"]: m for m in json.load(open(ROOT / "results" / "conformal_meta.json"))}["lab"]
qs, qn, eps = meta["q"]["split"], meta["q"]["normalized"], meta["eps"]
t = d["t_s"].to_numpy() / 60
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for ax, half, title, c in [(axs[0], np.full_like(mean, qs), "Split conformal: fixed ±%.1f %%" % (100 * qs), COL[0]),
                           (axs[1], qn * (spread + eps), "Ensemble-normalized conformal: widens on its own", COL[2])]:
    ax.fill_between(t, 100 * np.clip(mean - half, 0, 1), 100 * np.clip(mean + half, 0, 1), color=c, alpha=0.22, lw=0, label="90 % band")
    ax.plot(t, 100 * mean, color=c, lw=1.5, label="Estimate")
    ax.plot(t, 100 * d["soc"], color="#222222", lw=1.5, label="True SOC")
    ax.set_title(title, loc="left", fontsize=10, color=TXT)
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
axs[0].set_ylabel("SOC (%)")
fig.supxlabel("Minutes into the US06 drive at −20 °C (a temperature never seen in training)", fontsize=10, color=TXT)
fig.tight_layout()
fig.savefig(ROOT / "figures" / "trace_us06_n20.png", dpi=160)
print("figures written")
