# How far can a BMS trust its SOC estimate?

**Conformal uncertainty bands for a 1,713-parameter SOC network and four model-based filters (EKF, tuned EKF, SVSF, EK-SVSF), tested on LG 18650HG2 drive cycles from −20 °C to 40 °C.**

A state-of-charge (SOC) estimator gives a single number. A battery management system also needs to know how wrong that number might be, especially in conditions the estimator never saw: a colder morning, a hotter pack, a current sensor that has drifted.

This project takes the lightweight feature-based attention SOC network from McMaster ([Abdulmaksoud & Ahmed, ITEC 2025](https://doi.org/10.1109/itec63604.2025.11097926), [code](https://github.com/ahmedsalahacc/efficient-feature-attention-SoC-estimation)). First it reproduces the paper's accuracy on the official McMaster files. Then it puts a 90 % uncertainty band around the network's output using **conformal prediction** and checks whether the band actually holds at temperatures the network was not trained on. The same check is run on model-based filters (two extended Kalman filters, a smooth variable structure filter and an EK-SVSF), whose covariance already claims to be an uncertainty.

The short answer: a band calibrated in one set of conditions is only honest in those conditions. Some fixes work and some don't, and the tables below show which.

## What I found

0. **The paper's accuracy reproduces.** On the official prepared McMaster files, five training runs give 1.36-1.74 % RMSE (ensemble 1.38 %) with early stopping on held-out training data. If early stopping uses the archive's validation file, which is the −10 °C test set itself, the best run gives 1.24 %, against 1.23 % in the paper.
1. **One band width for all temperatures hides the cold.** Split conformal calibrated on drives from −10 to 25 °C gives ±1.8 % SOC. Its coverage is 97 % at 25 °C, but only 56 % at −10 °C, a temperature that *was* in training. At the two unseen temperatures it collapses: 29 % at −20 °C and 1 % at 40 °C, where the true SOC stays outside the band for over four hours straight.
2. **The ensemble knows when it is out of its depth.** Five copies of the network trained with different seeds disagree by about 0.7-0.9 % SOC at seen temperatures, but by 5.7 % at −20 °C and 15 % at 40 °C. Scaling the conformal band by that disagreement (normalized conformal) widens it automatically from ±1.6 % to ±7.6 % and ±19 %, and coverage at the unseen temperatures recovers to 81 % and 94 %. Wide bands like that aren't useful as an estimate, but they're an honest warning.
3. **It still misses being confidently wrong.** At −10 °C the five models agree with each other and are wrong together, so normalized conformal only reaches 51 %.
4. **The most reliable fix is one calibration drive per temperature.** Calibrating with a single extra drive cycle at the test temperature brings coverage to 77-91 % everywhere, including the two unseen temperatures. BMS teams already test cells at each temperature, so this mostly means keeping one more drive aside for calibration.
5. **The Kalman filters are accurate, but their own bands are overconfident.** A basic 1-RC EKF and a tuned 2-RC EKF both reach 0.3-1.7 % RMSE (partly because the SOC label is built from the same current the filters integrate; see Limitations). But their own 90 % bands (±1.645σ) cover only 26-88 % of the time, and the true SOC can sit outside them for over an hour. Conformal recalibration of σ helps with clean sensors (basic EKF: 83-97 % from −10 to 40 °C).
6. **The SVSF's uncertainty is the most honest one, and it stays honest when the sensor is wrong.** With a 1 % gain error and +50 mA offset on the current sensor, and a wrong starting SOC, the two EKFs and the EK-SVSF drift into a slow bias their own bands don't cover (7-68 % at five of six temperatures). Conformal recalibration on clean drives rescues some temperatures but not others (29-51 % at −10 and 10 °C). The SVSF's own band holds 71-100 %, and 93-100 % with conformal recalibration. The price is accuracy (0.8-3.8 % RMSE) and wider bands, up to ±11 % at −20 °C. This is the robustness the SVSF is designed for, showing up in its covariance. The network is barely affected by the sensor error because it doesn't integrate current: its coverage moves by 8 points at most. (The paper lists robustness to input noise as future work; this is one small piece of that.)
7. **The band costs almost nothing on a microcontroller.** The paper already runs one network on a Cortex-M4 (Arduino Nano 33 BLE, about 2 ms per estimate with TensorFlow Lite Micro). For a single network the band adds one stored constant. The five-model version fits on a TI TM4C123 (Cortex-M4F, 256 KB flash, 32 KB RAM) in about 4 KB of code, 32 KB of weights and 4 KB of RAM for the moving averages, and needs about 7,200 multiply-adds per estimate. The C code gives the same output as PyTorch to within 0.006 % SOC.

![Coverage of the 90 % band by temperature, neural network](figures/coverage_nn.png)

![A US06 drive at −20 °C: fixed band vs ensemble-normalized band](figures/trace_us06_n20.png)

The trace also shows something I didn't expect: after the drive ends (minute 36) the cell rests, the voltage recovers, and the network reads the recovering voltage as rising SOC. The fixed band misses it; the normalized band widens enough to keep the true value inside most of the time.

![Coverage of each filter's own 90 % band](figures/coverage_filters.png)

## Setup

**Data.** LG 18650HG2 cell tested at McMaster by Kollmeyer, Vidal, Naguib and Skells ([Mendeley Data, CC BY 4.0](https://doi.org/10.17632/cp3473x7xv.3)). Six temperatures; at each one, eight random "Mixed" drives and the four EPA cycles (UDDS, LA92, US06, HWFET).
- The reproduction (finding 0) uses the archive's own prepared files (`LG_HG2_Prepared_Dataset_McMasterUniversity_Jan_2020`), which cover −10 to 25 °C. They aren't included here; download the archive from Mendeley.
- Everything else needs separate drives and the −20 and 40 °C tests, which the prepared files don't have. For that I use the per-drive 1 Hz files from [MayankGangwal-code/ev-battery-soc-estimation](https://github.com/MayankGangwal-code/ev-battery-soc-estimation) (MIT) and apply the official preparation to them. They match the official files to about 2 mV on average (a few short spikes differ more, because spikes were cleaned differently), and the SOC label to within 0.06 % (see `data/README.md`).

**Official preparation** (worked out from the prepared files and their slides): 1 Hz samples; inputs V, I, T and trailing 500-sample moving averages of V and I; fixed min-max normalization with the archive's limits (`LGHG2_Min_Max_25degC_to_n10degC.mat`); SOC = 1 + Ah / 3.0 Ah. At −20 and 40 °C the normalized temperature falls outside [0, 1], as it would in a car.

**Splits for the uncertainty study, by whole drive cycle** (a drive never appears in two sets):

| | Cycles | Temperatures |
|---|---|---|
| Training | Mixed1-5 (17 drives, 119,030 s) | −10, 0, 10, 25 °C (the temperatures in the paper's test set) |
| Early stopping | Mixed6 | same |
| Conformal calibration | Mixed7-8 | same (for the per-temperature method, also at −20 and 40 °C; Mixed3 at 40 °C, where Mixed4-8 were aborted) |
| Test | UDDS, LA92, US06, HWFET (22 drives) | all six; −20 and 40 °C are unseen |

This training set is smaller than the official one (Mixed6-8 and the charges are held out), so the network here is a little less accurate than in the reproduction: 1.58-1.77 % RMSE per run over the four seen temperatures, 1.39 % for the ensemble.

**Model.** The network architecture and training recipe are taken unchanged from the authors' code: five residual attention layers, hidden size 8, 1,713 parameters; MSE, AdamW 1e-3, batch 2048, LR decay 0.98, early stopping patience 10. I trained it five times with seeds 0-4.

**Methods (all target 90 %, α = 0.1).**
- *Split conformal:* estimate ± q, where q is the ⌈(n+1)(1−α)⌉-th smallest absolute error on the calibration drives.
- *Ensemble ±1.645σ:* the five models' mean ± 1.645 × their standard deviation, with no calibration.
- *Normalized conformal:* score = |error| / (σ + ε), with ε = the median σ on calibration (0.65 % SOC). Band = mean ± q(σ + ε).
- *Per-temperature:* split conformal calibrated only on drives at the test temperature.
- *Basic EKF:* 1-RC Thevenin model, with R0, R1 and τ fitted per temperature on Mixed1 and the C/20 discharge OCV curve. Voltage noise is chosen on Mixed6 for RMSE only.
- *Tuned EKF, SVSF, EK-SVSF* (`src/filters.py`): 2-RC model fitted per temperature on Mixed1; state [SOC, V1, V2]. The SVSF (Habibi, 2007) maps its correction through the pseudo-inverse of H, x += H⁺(|e| + γ|e_prev|) sat(e/ψ), and propagates its covariance with the gain it actually used (after Gadsden & Habibi, 2013). The EK-SVSF uses the Kalman gain whenever the boundary layer that would match it is inside ψ, and the SVSF gain otherwise. All three are tuned by grid search on Mixed6 **with** the biased current sensor and a wrong start. With a clean sensor and a known start, plain coulomb counting is already perfect on this data, so clean tuning just switches the correction off.
- For every filter, its own band is ±1.645√P_SOC. The conformal version uses score = |error| / √P_SOC.

**Coverage** is the share of seconds in which the true SOC is inside the band. I also report the longest continuous stretch outside it, because a BMS cares more about 20 minutes of being wrong than about 20 scattered seconds.

## Full results

**Reproduction on the official files** (`scripts/paper_repro.py`, `results/paper_repro*.json`). RMSE in % SOC.

| Early stopping on | −10 °C | 0 °C | 10 °C | 25 °C | Pooled, 5 single runs | Pooled, ensemble |
|---|---|---|---|---|---|---|
| Last 10 % of each training temperature block | 1.65 | 1.34 | 1.51 | 1.00 | 1.36-1.74 | 1.38 |
| The archive's validation file (= −10 °C test set) | 1.10 | 1.12 | 1.47 | 1.03 | 1.24-1.65 | 1.19 |
| Paper (Table II; single model, early stopping on its validation subset) | 1.08 | 1.23 | 1.47 | 1.54 | 1.23 | |

The per-temperature columns are for the ensemble in my rows and for the single published model in the paper's row. The second row lets the test set choose the stopping epoch, so it's shown only to explain the gap, not as a fair result. The paper says the data was divided into training, validation and test subsets but doesn't say which drives went where, so I can't tell which of my two rows its setup is closer to.

**Uncertainty study.** Coverage / mean half-width (% SOC) on the test drives. Target is 90 %.

**Neural network (5-model ensemble), clean sensors**

| | −20 °C (unseen) | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C (unseen) |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 5.80 | 2.14 | 1.21 | 0.97 | 0.88 | 12.69 |
| Split conformal | 29 % / ±1.8 | 56 % / ±1.8 | 87 % / ±1.8 | 95 % / ±1.8 | 97 % / ±1.8 | 1 % / ±1.8 |
| Ensemble ±1.645σ | 85 % / ±9.4 | 39 % / ±1.5 | 58 % / ±1.2 | 66 % / ±1.2 | 74 % / ±1.1 | 97 % / ±24.9 |
| Normalized conformal | 81 % / ±7.6 | 51 % / ±1.9 | 80 % / ±1.6 | 91 % / ±1.6 | 93 % / ±1.6 | 94 % / ±18.9 |
| Per-temperature | 90 % / ±9.6 | 88 % / ±3.0 | 83 % / ±1.6 | 91 % / ±1.5 | 77 % / ±1.1 | 87 % / ±18.9 |
| Longest miss: split | 28 min | 19 min | 7 min | 3 min | 2 min | 250 min |
| Longest miss: normalized | 15 min | 19 min | 15 min | 4 min | 2 min | 5 min |
| Longest miss: per-temperature | 12 min | 7 min | 16 min | 4 min | 3 min | 26 min |

**Neural network, biased current sensor** (gain +1 %, offset +50 mA, 20 mA noise on the test drives only)

| | −20 °C (unseen) | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C (unseen) |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 5.78 | 1.98 | 1.19 | 0.94 | 0.84 | 12.75 |
| Split conformal | 30 % / ±1.8 | 61 % / ±1.8 | 88 % / ±1.8 | 96 % / ±1.8 | 98 % / ±1.8 | 1 % / ±1.8 |
| Normalized conformal | 81 % / ±7.6 | 60 % / ±1.9 | 83 % / ±1.6 | 92 % / ±1.6 | 95 % / ±1.6 | 94 % / ±18.9 |
| Per-temperature | 91 % / ±9.6 | 91 % / ±3.0 | 85 % / ±1.6 | 91 % / ±1.5 | 80 % / ±1.1 | 87 % / ±18.9 |

**Basic EKF, clean sensors, known start** (every filter is characterised at every temperature, so nothing is unseen)

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.38 | 0.85 | 0.49 | 0.45 | 0.36 | 0.28 |
| Own ±1.645σ | 26 % / ±0.4 | 49 % / ±0.4 | 81 % / ±0.5 | 57 % / ±0.4 | 39 % / ±0.3 | 54 % / ±0.2 |
| Conformal on σ (calibrated −10 to 25 °C) | 50 % / ±0.8 | 83 % / ±0.9 | 94 % / ±1.1 | 89 % / ±0.8 | 94 % / ±0.6 | 97 % / ±0.5 |
| Per-temperature | 97 % / ±3.2 | 87 % / ±1.1 | 88 % / ±0.8 | 89 % / ±0.8 | 71 % / ±0.4 | 96 % / ±0.5 |
| Longest miss: own band | 54 min | 80 min | 31 min | 66 min | 70 min | 92 min |

**Basic EKF, biased current sensor, starting at about 90 % SOC instead of 100 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.40 | 1.24 | 1.11 | 1.07 | 1.05 | 0.78 |
| Own ±1.645σ | 16 % / ±0.4 | 12 % / ±0.4 | 30 % / ±0.6 | 21 % / ±0.4 | 7 % / ±0.3 | 9 % / ±0.2 |
| Conformal on σ | 47 % / ±0.8 | 38 % / ±1.0 | 60 % / ±1.2 | 40 % / ±0.8 | 20 % / ±0.6 | 33 % / ±0.5 |
| Per-temperature | 97 % / ±3.3 | 49 % / ±1.1 | 45 % / ±0.9 | 40 % / ±0.8 | 14 % / ±0.4 | 29 % / ±0.5 |

**Tuned 2-RC EKF**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| Clean: RMSE (% SOC) | 1.67 | 0.92 | 0.49 | 0.44 | 0.44 | 0.47 |
| Clean: own ±1.645σ | 84 % / ±2.3 | 69 % / ±0.6 | 88 % / ±0.8 | 50 % / ±0.2 | 74 % / ±0.5 | 40 % / ±0.3 |
| Clean: conformal on σ | 100 % / ±4.3 | 87 % / ±1.0 | 98 % / ±1.5 | 75 % / ±0.4 | 96 % / ±0.9 | 83 % / ±0.6 |
| Biased sensor: RMSE (% SOC) | 1.05 | 1.55 | 0.83 | 1.10 | 0.65 | 0.52 |
| Biased sensor: own ±1.645σ | 95 % / ±2.3 | 32 % / ±0.7 | 68 % / ±0.9 | 18 % / ±0.2 | 39 % / ±0.5 | 37 % / ±0.3 |
| Biased sensor: conformal on σ | 100 % / ±4.3 | 51 % / ±1.3 | 98 % / ±1.7 | 29 % / ±0.4 | 91 % / ±0.9 | 76 % / ±0.6 |

**SVSF**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| Clean: RMSE (% SOC) | 2.78 | 1.88 | 1.68 | 1.28 | 0.83 | 0.76 |
| Clean: own ±1.645σ | 90 % / ±7.6 | 60 % / ±0.8 | 78 % / ±1.6 | 74 % / ±1.2 | 62 % / ±0.8 | 87 % / ±1.1 |
| Clean: conformal on σ | 96 % / ±13.8 | 74 % / ±1.5 | 91 % / ±2.8 | 92 % / ±2.2 | 94 % / ±1.5 | 98 % / ±2.1 |
| Biased sensor: RMSE (% SOC) | 3.32 | 3.83 | 2.02 | 1.50 | 0.87 | 0.80 |
| Biased sensor: own ±1.645σ | 100 % / ±11.4 | 90 % / ±5.8 | 79 % / ±2.7 | 79 % / ±2.0 | 71 % / ±0.9 | 91 % / ±1.2 |
| Biased sensor: conformal on σ | 100 % / ±20.7 | 97 % / ±10.5 | 93 % / ±4.9 | 93 % / ±3.6 | 95 % / ±1.7 | 98 % / ±2.2 |

**EK-SVSF**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| Clean: RMSE (% SOC) | 1.42 | 0.92 | 0.49 | 0.34 | 0.43 | 0.33 |
| Clean: own ±1.645σ | 1 % / ±0.4 | 69 % / ±0.6 | 88 % / ±0.8 | 86 % / ±0.5 | 76 % / ±0.5 | 91 % / ±0.5 |
| Clean: conformal on σ | 25 % / ±0.6 | 81 % / ±0.8 | 97 % / ±1.2 | 93 % / ±0.8 | 93 % / ±0.8 | 97 % / ±0.7 |
| Biased sensor: RMSE (% SOC) | 1.09 | 1.55 | 0.83 | 1.21 | 0.63 | 0.51 |
| Biased sensor: own ±1.645σ | 46 % / ±0.4 | 32 % / ±0.7 | 68 % / ±0.9 | 39 % / ±0.6 | 44 % / ±0.5 | 59 % / ±0.5 |
| Biased sensor: conformal on σ | 58 % / ±0.5 | 42 % / ±1.0 | 95 % / ±1.4 | 51 % / ±0.9 | 78 % / ±0.8 | 92 % / ±0.8 |

Every table is generated by `scripts/tables.py` from `results/conformal_results.csv`. The full version, with all per-temperature and longest-miss rows, is in `results/tables.md`.

**Stress test.** A network trained at 25 °C only has 8-27 % RMSE at every other temperature. Its five copies disagree by 25-46 % SOC there, so the normalized band becomes huge (±21-38 %). It covers 96-100 % from −20 to 10 °C, but only 49 % at 40 °C. The ensemble works as an alarm, not a fix, and even the alarm isn't guaranteed.

## On a microcontroller

`firmware/` has a plain C99 version: no heap, only `<math.h>`, and one call per second (`soc_step(V, I, T)` returns the SOC, the band and the spread). It keeps the two 500-sample moving averages itself and normalizes with the official limits. BatchNorm is folded into the next layer by `scripts/export_c.py`.

| | Single network | 5-model ensemble + band |
|---|---|---|
| Weights (float32, flash) | about 6.5 KB | 32.4 KB |
| Code, Cortex-M4F, `-Os` (excluding libm `expf`/`sqrtf`) | n/a | 4.0 KB |
| Static RAM (two 500-sample ring buffers) | 4.0 KB | 4.0 KB |
| Work per estimate | 1,432 MAC, 41 `expf` | 7,160 MAC, 205 `expf` |
| Extra cost of the conformal band | 1 constant | 2 constants |

Sizes come from compiling `soc_estimator.c` for `thumb-freestanding-eabihf`, `-mcpu=cortex_m4+vfp4d16sp` (zig cc 0.17). The TM4C123GH6PM has 256 KB of flash and 32 KB of RAM, so the ensemble uses about 14 % of the flash and 12 % of the RAM. My multiply-add count per network (1,432) is close to the paper's 1,624 FLOPs; the two count slightly different things.

**I have not measured run time on hardware.** The paper measured about 2 ms for one network on an Arduino Nano 33 BLE (Cortex-M4, 64 MHz) with TensorFlow Lite Micro. Five networks would then take roughly 10 ms with that runtime, which is still about 1 % of the 1 s sampling period. Plain C without an interpreter may well be faster, but that's a guess until it's measured on a board.

`firmware/host_test.c` runs the C code on one US06 drive per temperature (21,218 samples) and compares it with PyTorch: the largest difference is 5.7 × 10⁻⁵ (0.006 % SOC) on the estimate and 4.3 × 10⁻⁵ on the spread, from float32 rounding.

## Limitations

- **Matching the paper's number.** My best run matches the reported 1.23 % only when early stopping uses the −10 °C test file. With a clean hold-out the best run gives 1.36 %. The paper doesn't list which drives it used for validation, so this says nothing about how the published number was obtained.
- **The uncertainty study uses a smaller training set** than the official one, because it needs drives held out for calibration. Its accuracy (1.39 % ensemble) is close to, but not the same as, the reproduction.
- **The per-drive files are a third-party 1 Hz resample** of the McMaster raw data, prepared here the official way. They match the official prepared files closely but not exactly (voltage spikes are removed differently).
- **Samples within a drive aren't exchangeable.** Conformal guarantees here are at best per drive cycle, and calibration has only 8 drives per temperature (1 at 40 °C). Each temperature has 3-4 test drives, so coverage numbers move by several points from drive to drive (`min_cycle_coverage` in the results file).
- **The filters' accuracy is flattered.** The SOC label is the integral of the measured current, which is exactly what each filter's prediction step does, so with clean sensors and a known start they are close to perfect by construction. That is why the sensor-error condition is there.
- **My SVSF is a simple textbook variant** (pseudo-inverse of H for one measurement and three states). It is not the reduced-order or time-varying boundary layer formulations in the SVSF literature, which may be more accurate. Filter settings come from a small grid tuned on one drive per temperature, and some chosen values sit at the edge of the grid.
- **One cell, one new cell, no ageing.** State-of-health changes are a different kind of shift that this doesn't test.

## Next steps

- Measure run time and energy on a real Cortex-M4F board, as the paper did for one network.
- Repeat the filter comparison with the SVSF formulations used in the literature and with an adaptive-noise EKF.
- Online recalibration (adaptive conformal inference) using moments when the true SOC is known: full charge, or a long rest where OCV can be read.
- Repeat with ageing data.

## Reproduce

```bash
pip install -r requirements.txt
# reproduction on the official files: download the Mendeley archive, then unzip
# LG_HG2_Prepared_Dataset_McMasterUniversity_Jan_2020/LGHG2@n10C_to_25degC.zip into a folder
# (it holds Train/, Test/, Validation/ and Other_Files/)
python scripts/paper_repro.py <that folder>
python scripts/paper_repro.py <that folder> --val-on-test
# uncertainty study (data included)
python scripts/train.py lab t25          # 10 small models, a few minutes on a laptop CPU; skips models already trained
python scripts/predict.py lab t25
python scripts/predict.py lab --sensor
python scripts/ekf_baseline.py
python scripts/ekf_baseline.py --sensor
python scripts/filters_baseline.py           # tuned 2-RC EKF, SVSF, EK-SVSF, under a minute
python scripts/filters_baseline.py --sensor
python scripts/conformal.py
python scripts/tables.py && python scripts/figures.py
python scripts/export_c.py && cd firmware && cc -O2 -std=c99 host_test.c soc_estimator.c -lm -o host_test && ./host_test
```

Or open `notebooks/run_all.ipynb` in Colab. It keeps the repo and every result in Google Drive, so if the session restarts, it picks up from what's already saved.

## Credits and licences

- Network architecture: [ahmedsalahacc/efficient-feature-attention-SoC-estimation](https://github.com/ahmedsalahacc/efficient-feature-attention-SoC-estimation), Apache License 2.0 (see `NOTICE`). A. Abdulmaksoud and R. Ahmed, "Lightweight Feature-Based Attention Network for Li-Ion Battery SOC Estimation," IEEE ITEC+EATS 2025.
- Data: P. Kollmeyer, C. Vidal, M. Naguib, M. Skells, "LG 18650HG2 Li-ion Battery Data and Example Deep Neural Network xEV SOC Estimator Script," Mendeley Data V3, 2020, doi:10.17632/cp3473x7xv.3, CC BY 4.0 (the archive with the prepared files). The paper cites the raw data release, M. Naguib, "LG 18650HG2 Li-ion Battery Data," Mendeley Data, 2020, doi:10.17632/b5mj79w5w9.1. 1 Hz per-drive processing by MayankGangwal-code/ev-battery-soc-estimation (MIT).
- Everything else: MIT, © 2026 Nouran Mohamed El-Sayed.
