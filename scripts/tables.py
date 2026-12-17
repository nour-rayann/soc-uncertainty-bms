"""Print the README tables from results/ (so every number in the README comes from a file)."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
res = pd.read_csv(ROOT / "results" / "conformal_results.csv")
order = ["n20degC", "n10degC", "0degC", "10degC", "25degC", "40degC"]
lab = {"n20degC": "−20 °C (unseen)", "n10degC": "−10 °C", "0degC": "0 °C", "10degC": "10 °C", "25degC": "25 °C", "40degC": "40 °C (unseen)"}
out = []


def table(setting, methods, title):
    out.append(f"\n**{title}**\n")
    r = res[res.setting == setting]
    first = r[r.method == list(methods)[0]].set_index("temp").loc[order]
    names = lab if setting.split("_")[0] in ("lab", "t25") else {t: v.replace(" (unseen)", "") for t, v in lab.items()}
    hdr = "| | " + " | ".join(names[t] for t in order) + " |"
    out.append(hdr)
    out.append("|" + "---|" * (len(order) + 1))
    out.append("| RMSE (% SOC) | " + " | ".join(f"{v:.2f}" for v in first["rmse_pct"]) + " |")
    for m, name in methods.items():
        d = r[r.method == m].set_index("temp").loc[order]
        out.append(f"| {name}: coverage / ± width | " + " | ".join(f"{100*c:.0f} % / ±{w:.1f}" for c, w in zip(d["coverage"], d["half_width_pct"])) + " |")
    for m, name in methods.items():
        d = r[r.method == m].set_index("temp").loc[order]
        out.append(f"| {name}: longest miss | " + " | ".join(f"{s/60:.0f} min" if s >= 60 else f"{s} s" for s in d["longest_miss_s"]) + " |")


nn = {"split": "Split conformal", "ens_gauss": "Ensemble ±1.645σ", "normalized": "Normalized conformal", "per_temp": "Per-temperature"}
table("lab", nn, "Neural network (5-model ensemble), clean sensors")
table("lab_sensor", nn, "Neural network, biased current sensor")
table("lab_flipped", nn, "Neural network, opposite sensor fault (gain -1 %, offset -50 mA)")
conds = [("", "clean sensors, known start"), ("_sensor", "biased current sensor, start at 90 %"),
         ("_flipped", "opposite sensor fault, start at 90 %"), ("_sensoronly", "biased current sensor, known start")]
for f, label in [("ekf", "Basic EKF"), ("ekf2", "Tuned 2-RC EKF"), ("svsf", "SVSF"), ("eksvsf", "EK-SVSF, tuned for RMSE"),
                 ("eksvsfsw", "EK-SVSF, required to switch")]:
    m = {f + "_self": "Own ±1.645σ", f + "_normalized": "Conformal on σ", f + "_per_temp": "Per-temperature"}
    for c, cond in conds:
        table(f + c, m, f"{label}, {cond}")

# how often the EK-SVSF used the SVSF gain, over all seconds of the test drives
out.append("\n**Share of seconds in which the EK-SVSF used the SVSF gain (%)**\n")
out.append("| | " + " | ".join(lab[t].replace(" (unseen)", "") for t in order) + " |")
out.append("|" + "---|" * (len(order) + 1))
for f, label in [("eksvsf", "tuned for RMSE"), ("eksvsfsw", "required to switch")]:
    for c, cond in conds:
        g = pd.read_csv(ROOT / "results" / f"svsf_gain_share{c}.csv").query("filter == @f")
        v = (g.n * g.svsf_share).groupby(g.temp).sum() / g.groupby("temp").n.sum()
        out.append(f"| {label}, {cond} | " + " | ".join(f"{100*v[t]:.1f}" for t in order) + " |")

r = pd.read_csv(ROOT / "results" / "restart_test.csv")
out.append("\n**Estimator restarted in the middle of a drive, first 500 s (neural network, normalized conformal)**\n")
out.append("| Temperature | Case | RMSE (% SOC) | Coverage |\n|---|---|---|---|")
out += [f"| {lab[x.temp]} | {x.case} | {x.rmse_pct:.2f} | {100*x.coverage:.0f} % |" for x in r.itertuples()]

# pooled numbers
p = pd.read_csv(ROOT / "results" / "preds_lab.csv.gz")
p = p[p.cycle.isin(["UDDS", "LA92", "US06", "HWFET"])]
P = p[[c for c in p.columns if c.startswith("p")]].to_numpy()
seen = p.temp.isin(["n10degC", "0degC", "10degC", "25degC"]).to_numpy()
e_mean = P.mean(1) - p.soc.to_numpy()
single = [np.sqrt(np.mean((P[seen, k] - p.soc.to_numpy()[seen]) ** 2)) for k in range(P.shape[1])]
s25 = (p.temp == "25degC").to_numpy()
single25 = [np.sqrt(np.mean((P[s25, k] - p.soc.to_numpy()[s25]) ** 2)) for k in range(P.shape[1])]
meta = {m["setting"]: m for m in json.load(open(ROOT / "results" / "conformal_meta.json"))}
out.append("\n**Pooled**\n")
out.append(f"- ensemble RMSE over the four seen temperatures: {100*np.sqrt(np.mean(e_mean[seen]**2)):.2f} %")
out.append(f"- single-model RMSE over the four seen temperatures, 5 seeds: {', '.join(f'{100*x:.2f}' for x in single)} %")
out.append(f"- single-model RMSE at 25 °C, 5 seeds: {', '.join(f'{100*x:.2f}' for x in single25)} %")
cov = res[(res.setting == 'lab') & (res.method == 'split') & res.temp.isin(['n10degC', '0degC', '10degC', '25degC'])]
out.append(f"- split conformal, seen temperatures: per-temperature coverage {', '.join(f'{100*c:.0f}' for c in cov.coverage)} %")
out.append(f"- mean ensemble spread by temperature (% SOC): " + ", ".join(f"{lab[t]} {100*meta['lab']['mean_spread_by_temp'][t]:.2f}" for t in order))
out.append(f"- t25 stress test (trained at 25 °C only): RMSE at other temperatures " + ", ".join(f"{v:.0f}" for v in res[(res.setting=='t25')&(res.method=='split')&(res.temp!='25degC')].rmse_pct) + " %; mean spread " + ", ".join(f"{100*meta['t25']['mean_spread_by_temp'][t]:.0f}" for t in order if t!='25degC') + " %")
out.append(f"- conformal constants (lab): split q = ±{100*meta['lab']['q']['split']:.2f} % SOC; normalized q = {meta['lab']['q']['normalized']:.3f}, eps = {100*meta['lab']['eps']:.3f} % SOC; calibration samples {meta['lab']['n_cal_samples']}")
txt = "\n".join(out)
(ROOT / "results" / "tables.md").write_text(txt + "\n")
print(txt)
