# How far can a BMS trust its SOC estimate?

**Conformal uncertainty bands for a 1,713-parameter SOC network and four model-based filters (EKF, tuned EKF, SVSF, EK-SVSF), tested on LG 18650HG2 drive cycles from −20 °C to 40 °C.**

A state-of-charge (SOC) estimator gives a single number. A battery management system also needs to know how wrong that number might be, especially in conditions the estimator never saw: a colder morning, a hotter pack, a current sensor that has drifted.

This project takes the lightweight feature-based attention SOC network from McMaster ([Abdulmaksoud & Ahmed, ITEC 2025](https://doi.org/10.1109/itec63604.2025.11097926), [code](https://github.com/ahmedsalahacc/efficient-feature-attention-SoC-estimation)). First it reproduces the paper's accuracy on the official McMaster files. Then it puts a 90 % uncertainty band around the network's output using **conformal prediction** and checks whether the band actually holds at temperatures the network was not trained on. The same check is run on model-based filters (two extended Kalman filters, a smooth variable structure filter and an EK-SVSF), whose covariance already claims to be an uncertainty.

The short answer: a band calibrated in one set of conditions is only honest in those conditions. Some fixes work and some don't, and the tables below show which.

## What I found

0. **The paper's accuracy reproduces.** On the official prepared McMaster files, five training runs give 1.36-1.74 % RMSE (ensemble 1.38 %) with early stopping on held-out training data. If early stopping uses the archive's validation file, which is the −10 °C test set itself, the best run gives 1.24 %, against 1.23 % in the paper.
1. **One band width for all temperatures hides the cold.** Split conformal calibrated on drives from −10 to 25 °C gives ±1.8 % SOC. Its coverage is 97 % at 25 °C, but only 56 % at −10 °C, a temperature that *was* in training. At the two unseen temperatures it collapses: 29 % at −20 °C and 1 % at 40 °C, where the true SOC stays outside the band for over four hours straight.
2. **The ensemble knows when it is out of its depth.** Five copies of the network trained with different seeds disagree by about 0.8-1.0 % SOC at seen temperatures, but by 6.4 % at −20 °C and 17 % at 40 °C. Scaling the conformal band by that disagreement (normalized conformal) widens it automatically from ±1.6 % to ±7.6 % and ±19 %, and coverage at the unseen temperatures recovers to 81 % and 94 %. Wide bands like that aren't useful as an estimate, but they're an honest warning.
3. **It still misses being confidently wrong.** At −10 °C the five models agree with each other and are wrong together, so normalized conformal only reaches 51 %. The calibration set pools four temperatures, so the larger errors at −10 °C are diluted: the band there averages ±1.9 %, while calibrating at −10 °C alone gives ±3.0 %.
4. **The most reliable fix is calibrating at each temperature.** Calibrating with drives from the test temperature (two, or one at 40 °C) brings coverage to 77-91 % everywhere, including the two unseen temperatures. BMS teams already test cells at each temperature, so this mostly means keeping a drive or two aside for calibration.
5. **The Kalman filters are accurate, but their own bands are overconfident.** A basic 1-RC EKF and a tuned 2-RC EKF both reach 0.3-1.7 % RMSE (partly because the SOC label is built from the same current the filters integrate; see Limitations). But their own 90 % bands (±1.645σ) cover only 26-88 % of the time, and the true SOC can sit outside them for over an hour. Conformal recalibration of σ helps with clean sensors (basic EKF: 83-97 % from −10 to 40 °C).
6. **With a faulty sensor, the SVSF's own band covers the most, but not because it notices the fault.** The main fault test has a 1 % gain error and +50 mA offset on the current sensor, plus a wrong starting SOC. There the SVSF's own band covers 71-100 %, against 7-95 % for the two EKFs and the EK-SVSF, which drift into a slow bias their bands don't cover. The price is accuracy (0.8-3.8 % RMSE) and wide bands in the cold. Three things qualify this:
   - *The wider band comes from the start, not the fault.* The test also tells each filter that its starting SOC is uncertain. With only the sensor fault, the SVSF's band doesn't widen at all, and it covers 48-91 %. That is still more than the tuned EKF at five of six temperatures.
   - *At −10 °C the SVSF hardly corrects.* Tuning picked ψ = 30 V, the top of the grid, while the voltage errors there stay below 0.3 V. The filter is close to plain coulomb counting, doesn't recover well from the wrong start, and has its worst RMSE (3.8 %). Its 90 % coverage there comes from the wide starting uncertainty, so it isn't evidence that the SVSF works well.
   - *It depends on the fault.* The filters were tuned on the same fault. With the opposite one (−1 %, −50 mA) and no retuning, the SVSF covers 60-100 % and is the best of the four at −20 to 10 °C, but not at 25 and 40 °C.

   The network is less sensitive, because it doesn't integrate current: its calibrated bands gain at most 8 points of coverage with the first fault (51 to 60 % at −10 °C) and lose at most 7 with the opposite one. (The paper lists robustness to input noise as future work; this is one small piece of that.)
7. **Making the EK-SVSF switch didn't help here.** Tuned for RMSE only, the EK-SVSF uses the Kalman gain in more than 99 % of steps, and at −10 and 0 °C it is identical to the tuned EKF. So I also tuned it with smaller ψ values and required the SVSF gain in at least 5 % of the tuning drive. That version switches in 5-16 % of steps, but with the first fault it is less accurate at five of six temperatures (10.0 % against 1.1 % RMSE at −20 °C), and its own band still covers only 27-67 %. On the tuning drives, more switching mostly meant more error. This is about my simple SVSF gain, not about EK-SVSFs in general.
8. **The band costs almost nothing on a microcontroller.** The paper already runs one network on a Cortex-M4 (Arduino Nano 33 BLE, about 2 ms per estimate with TensorFlow Lite Micro). For a single network the band adds one stored constant. The five-model version fits on a TI TM4C123 (Cortex-M4F, 256 KB flash, 32 KB RAM) in about 4 KB of code, 32 KB of weights and 4 KB of RAM for the moving averages, and needs about 7,200 multiply-adds per estimate. The C code gives the same output as PyTorch to within 0.006 % SOC.

![Coverage of the 90 % band by temperature, neural network](figures/coverage_nn.png)

![A US06 drive at −20 °C: fixed band vs ensemble-normalized band](figures/trace_us06_n20.png)

The trace also shows something I didn't expect: after the drive ends (minute 36) the cell rests, the voltage recovers, and the network reads the recovering voltage as rising SOC. The fixed band misses it; the normalized band widens enough to keep the true value inside most of the time.

![Coverage of each filter's own 90 % band](figures/coverage_filters.png)

## Setup

**Data.** LG 18650HG2 cell tested at McMaster by Kollmeyer, Vidal, Naguib and Skells ([Mendeley Data, CC BY 4.0](https://doi.org/10.17632/cp3473x7xv.3)). Six temperatures; up to eight random "Mixed" drives and the four EPA cycles (UDDS, LA92, US06, HWFET) at each. There is no Mixed3 at 0 and 10 °C, and some drives were aborted or have logger gaps (`data/README.md`).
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
- *Ensemble ±1.645σ:* the five models' mean ± 1.645 × their sample standard deviation (n − 1), with no calibration.
- *Normalized conformal:* score = |error| / (σ + ε), with ε = the median σ on calibration (0.73 % SOC). Band = mean ± q(σ + ε).
- *Per-temperature:* split conformal calibrated only on drives at the test temperature.
- *Basic EKF:* 1-RC Thevenin model, with R0, R1 and τ fitted per temperature on Mixed1 and the C/20 discharge OCV curve. Voltage noise is chosen on Mixed6 (Mixed2 at 40 °C, where Mixed6 was aborted) for RMSE only.
- *Tuned EKF, SVSF, EK-SVSF* (`src/filters.py`): 2-RC model fitted per temperature on Mixed1; state [SOC, V1, V2]. The SVSF (Habibi, 2007) maps its correction through the pseudo-inverse of H, x += H⁺(|e| + γ|e_prev|) sat(e/ψ), and propagates its covariance with the gain it actually used (after Gadsden & Habibi, 2013). The EK-SVSF uses the Kalman gain whenever the boundary layer that would match it is inside ψ, and the SVSF gain otherwise. They are tuned by grid search on Mixed6 (Mixed2 at 40 °C) **with** the biased current sensor and a wrong start. With a clean sensor and a known start, plain coulomb counting is already perfect on this data, so clean tuning just switches the correction off. The EK-SVSF is tuned twice: once for RMSE only, and once allowing only settings that use the SVSF gain in at least 5 % of the tuning drive. No setting was chosen on the test drives.
- *Fault tests:* the main one is the fault used for tuning, with a start at about 90 % SOC and a starting σ of 10 % (clean runs start at 100 % with σ = 1 %). Two controls keep the settings fixed: the opposite fault (gain −1 %, offset −50 mA) with the same wrong start, and the original fault with a known start.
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
| Ensemble ±1.645σ | 87 % / ±10.6 | 43 % / ±1.7 | 63 % / ±1.3 | 72 % / ±1.3 | 79 % / ±1.3 | 99 % / ±27.9 |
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

**Neural network, opposite sensor fault** (gain −1 %, offset −50 mA)

| | −20 °C (unseen) | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C (unseen) |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 5.84 | 2.35 | 1.29 | 1.04 | 0.93 | 12.64 |
| Split conformal | 27 % / ±1.8 | 49 % / ±1.8 | 84 % / ±1.8 | 93 % / ±1.8 | 96 % / ±1.8 | 1 % / ±1.8 |
| Normalized conformal | 81 % / ±7.7 | 45 % / ±1.8 | 75 % / ±1.6 | 88 % / ±1.6 | 91 % / ±1.6 | 94 % / ±18.9 |
| Per-temperature | 90 % / ±9.6 | 81 % / ±3.0 | 78 % / ±1.6 | 87 % / ±1.5 | 75 % / ±1.1 | 88 % / ±18.9 |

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
| Opposite fault: RMSE (% SOC) | 2.96 | 1.74 | 0.80 | 1.10 | 0.27 | 0.43 |
| Opposite fault: own ±1.645σ | 72 % / ±2.3 | 31 % / ±0.7 | 71 % / ±0.9 | 26 % / ±0.2 | 89 % / ±0.5 | 43 % / ±0.3 |
| Opposite fault: conformal on σ | 93 % / ±4.3 | 50 % / ±1.2 | 96 % / ±1.6 | 35 % / ±0.4 | 98 % / ±0.9 | 90 % / ±0.6 |
| Biased sensor, known start: own ±1.645σ | 95 % / ±2.3 | 27 % / ±0.6 | 68 % / ±0.8 | 16 % / ±0.2 | 37 % / ±0.5 | 37 % / ±0.3 |

**SVSF**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| Clean: RMSE (% SOC) | 2.78 | 1.88 | 1.68 | 1.28 | 0.83 | 0.76 |
| Clean: own ±1.645σ | 90 % / ±7.6 | 60 % / ±0.8 | 78 % / ±1.6 | 74 % / ±1.2 | 62 % / ±0.8 | 87 % / ±1.1 |
| Clean: conformal on σ | 96 % / ±13.8 | 74 % / ±1.5 | 91 % / ±2.8 | 92 % / ±2.2 | 94 % / ±1.5 | 98 % / ±2.1 |
| Biased sensor: RMSE (% SOC) | 3.32 | 3.83 | 2.02 | 1.50 | 0.87 | 0.80 |
| Biased sensor: own ±1.645σ | 100 % / ±11.4 | 90 % / ±5.8 | 79 % / ±2.7 | 79 % / ±2.0 | 71 % / ±0.9 | 91 % / ±1.2 |
| Biased sensor: conformal on σ | 100 % / ±20.7 | 97 % / ±10.5 | 93 % / ±4.9 | 93 % / ±3.6 | 95 % / ±1.7 | 98 % / ±2.2 |
| Opposite fault: RMSE (% SOC) | 3.27 | 3.91 | 1.95 | 1.47 | 0.96 | 0.91 |
| Opposite fault: own ±1.645σ | 100 % / ±11.4 | 78 % / ±5.1 | 83 % / ±2.6 | 77 % / ±1.9 | 60 % / ±0.9 | 85 % / ±1.2 |
| Opposite fault: conformal on σ | 100 % / ±20.7 | 89 % / ±9.3 | 94 % / ±4.7 | 96 % / ±3.5 | 94 % / ±1.7 | 98 % / ±2.2 |
| Biased sensor, known start: own ±1.645σ | 91 % / ±7.6 | 48 % / ±0.8 | 76 % / ±1.6 | 76 % / ±1.2 | 69 % / ±0.8 | 91 % / ±1.1 |

**EK-SVSF, tuned for RMSE** (uses the Kalman gain in more than 99 % of steps)

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| Clean: RMSE (% SOC) | 1.42 | 0.92 | 0.49 | 0.34 | 0.43 | 0.33 |
| Clean: own ±1.645σ | 1 % / ±0.4 | 69 % / ±0.6 | 88 % / ±0.8 | 86 % / ±0.5 | 76 % / ±0.5 | 91 % / ±0.5 |
| Clean: conformal on σ | 25 % / ±0.6 | 81 % / ±0.8 | 97 % / ±1.2 | 93 % / ±0.8 | 93 % / ±0.8 | 97 % / ±0.7 |
| Biased sensor: RMSE (% SOC) | 1.09 | 1.55 | 0.83 | 1.21 | 0.63 | 0.51 |
| Biased sensor: own ±1.645σ | 46 % / ±0.4 | 32 % / ±0.7 | 68 % / ±0.9 | 39 % / ±0.6 | 44 % / ±0.5 | 59 % / ±0.5 |
| Biased sensor: conformal on σ | 58 % / ±0.5 | 42 % / ±1.0 | 95 % / ±1.4 | 51 % / ±0.9 | 78 % / ±0.8 | 92 % / ±0.8 |
| Opposite fault: RMSE (% SOC) | 1.90 | 1.74 | 0.80 | 1.33 | 0.32 | 0.27 |
| Opposite fault: own ±1.645σ | 1 % / ±0.4 | 31 % / ±0.7 | 71 % / ±0.9 | 37 % / ±0.6 | 87 % / ±0.5 | 91 % / ±0.5 |
| Opposite fault: conformal on σ | 7 % / ±0.5 | 42 % / ±1.0 | 89 % / ±1.3 | 50 % / ±0.9 | 95 % / ±0.8 | 96 % / ±0.7 |
| Biased sensor, known start: own ±1.645σ | 38 % / ±0.4 | 27 % / ±0.6 | 68 % / ±0.8 | 41 % / ±0.5 | 39 % / ±0.5 | 53 % / ±0.5 |

**EK-SVSF, required to switch** (same filter; only settings that use the SVSF gain in at least 5 % of the tuning drive were allowed)

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| Steps using the SVSF gain, biased sensor | 16 % | 7 % | 5 % | 5 % | 8 % | 5 % |
| Clean: RMSE (% SOC) | 9.61 | 2.77 | 1.22 | 0.92 | 0.77 | 0.55 |
| Clean: own ±1.645σ | 30 % / ±3.3 | 46 % / ±1.0 | 79 % / ±1.1 | 72 % / ±0.8 | 46 % / ±0.6 | 56 % / ±0.5 |
| Clean: conformal on σ | 66 % / ±7.7 | 81 % / ±2.4 | 96 % / ±2.6 | 97 % / ±1.9 | 98 % / ±1.5 | 98 % / ±1.2 |
| Biased sensor: RMSE (% SOC) | 9.98 | 2.74 | 1.28 | 1.14 | 0.82 | 0.68 |
| Biased sensor: own ±1.645σ | 27 % / ±3.4 | 44 % / ±1.0 | 67 % / ±1.1 | 45 % / ±0.9 | 51 % / ±0.7 | 51 % / ±0.6 |
| Biased sensor: conformal on σ | 59 % / ±7.8 | 81 % / ±2.4 | 96 % / ±2.6 | 74 % / ±2.1 | 91 % / ±1.6 | 91 % / ±1.3 |
| Opposite fault: RMSE (% SOC) | 9.04 | 2.83 | 1.39 | 1.22 | 0.76 | 0.55 |
| Opposite fault: own ±1.645σ | 34 % / ±3.5 | 45 % / ±1.1 | 70 % / ±1.1 | 41 % / ±0.9 | 47 % / ±0.6 | 67 % / ±0.5 |
| Opposite fault: conformal on σ | 74 % / ±8.1 | 80 % / ±2.5 | 95 % / ±2.6 | 75 % / ±2.1 | 96 % / ±1.4 | 97 % / ±1.2 |

Every table is generated by `scripts/tables.py` from `results/conformal_results.csv`. The full version, with all per-temperature and longest-miss rows, is in `results/tables.md`.

**Stress test.** A network trained at 25 °C only has 8-27 % RMSE at every other temperature. Its five copies disagree by 28-51 % SOC there, so the normalized band becomes huge (±21-38 %). It covers 96-100 % from −20 to 10 °C, but only 49 % at 40 °C. The ensemble works as an alarm, not a fix, and even the alarm isn't guaranteed.

## On a microcontroller

`firmware/` has a plain C99 version: no heap, only `<math.h>`, and one call per second (`soc_step(V, I, T)` returns the SOC, the band and the spread). It keeps the two 500-sample moving averages itself and normalizes with the official limits. A NaN or infinite reading is replaced by the last valid one, so one bad sample can't break the averages. BatchNorm is folded into the next layer by `scripts/export_c.py`.

| | Single network | 5-model ensemble + band |
|---|---|---|
| Weights (float32, flash) | about 6.5 KB | 32.4 KB |
| Code, Cortex-M4F, `-Os` (excluding libm `expf`/`sqrtf`) | n/a | 4.2 KB |
| Static RAM (two 500-sample ring buffers) | 4.0 KB | 4.0 KB |
| Work per estimate | 1,432 MAC, 41 `expf` | 7,160 MAC, 205 `expf` |
| Extra cost of the conformal band | 1 constant | 2 constants |

Sizes come from compiling `soc_estimator.c` for `thumb-freestanding-eabihf`, `-mcpu=cortex_m4+vfp4d16sp` (zig cc 0.17). The TM4C123GH6PM has 256 KB of flash and 32 KB of RAM, so the ensemble uses about 14 % of the flash and 12 % of the RAM. My multiply-add count per network (1,432) is close to the paper's 1,624 FLOPs; the two count slightly different things.

**I have not measured run time on hardware.** The paper measured about 2 ms for one network on an Arduino Nano 33 BLE (Cortex-M4, 64 MHz) with TensorFlow Lite Micro. Five networks would then take roughly 10 ms with that runtime, which is still about 1 % of the 1 s sampling period. Plain C without an interpreter may well be faster, but that's a guess until it's measured on a board.

`firmware/host_test.c` runs the C code on one US06 drive per temperature (21,218 samples) and compares it with PyTorch: the largest difference is 5.4 × 10⁻⁵ (0.005 % SOC) on the estimate and 4.8 × 10⁻⁵ on the spread, from float32 rounding.

## Limitations

- **Matching the paper's number.** My best run matches the reported 1.23 % only when early stopping uses the −10 °C test file. With a clean hold-out the best run gives 1.36 %. The paper doesn't list which drives it used for validation, so this says nothing about how the published number was obtained.
- **The uncertainty study uses a smaller training set** than the official one, because it needs drives held out for calibration. Its accuracy (1.39 % ensemble) is close to, but not the same as, the reproduction.
- **The exact numbers depend on the training run, mostly at 40 °C.** I retrained all five networks with the same seeds on another machine and PyTorch version (`results/retrain_check.csv`). The pattern is the same: split conformal fails at −20, −10 and 40 °C, normalized conformal reaches only 52 % at −10 °C, and per-temperature calibration gives 76-93 %. But at 40 °C the RMSE is 8.6 % instead of 12.7 %, and split conformal covers 20 % instead of 1 %.
- **The per-drive files are a third-party 1 Hz resample** of the McMaster raw data, prepared here the official way. They match the official prepared files closely but not exactly (voltage spikes are removed differently).
- **Samples within a drive aren't exchangeable.** Conformal guarantees here are at best per drive cycle, and calibration has only 2 drives per temperature (1 at 40 °C), so 8 in total for the bands calibrated at the four seen temperatures. Each temperature has 3-4 test drives, so coverage numbers move by several points from drive to drive (`min_cycle_coverage` in the results file).
- **The filters' accuracy is flattered.** The SOC label is the integral of the measured current, which is exactly what each filter's prediction step does, so with clean sensors and a known start they are close to perfect by construction. That is why the sensor-error condition is there.
- **My SVSF is a simple textbook variant** (pseudo-inverse of H for one measurement and three states). It is not the reduced-order or time-varying boundary layer formulations in the SVSF literature, which may be more accurate. Filter settings come from a small grid tuned on one drive per temperature, and some chosen values sit at the edge of the grid (ψ = 30 V for the SVSF at −10 °C). In the 2-RC fit at 40 °C the slow time constant also stops at its lower limit (30 s), so that fit may not be the best one.
- **Starting in the middle of a drive.** Every recorded drive starts full, with empty 500-second averages, so the network never learned to start at, say, 60 %. Clearing the averages partway through the test drives raises the RMSE over the next 500 s from 0.8-1.6 % to 1.1-3.1 % at the seen temperatures, and normalized coverage falls, at 10 °C from 92 % to 55 % (`scripts/restart_test.py`). A product should save the averages at power-off or widen the band until they fill.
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
python scripts/train.py lab t25 --force  # 10 small models, a few minutes on a laptop CPU
python scripts/predict.py lab t25
python scripts/predict.py lab --sensor
python scripts/predict.py lab --flipped
for c in "" --sensor --flipped --sensoronly; do
  python scripts/ekf_baseline.py $c
  python scripts/filters_baseline.py $c      # tuned 2-RC EKF, SVSF, two EK-SVSFs
done
python scripts/conformal.py
python scripts/restart_test.py
python scripts/tables.py && python scripts/figures.py
python scripts/export_c.py && cd firmware && cc -O2 -std=c99 host_test.c soc_estimator.c -lm -o host_test && ./host_test
```

The repo includes the trained models and saved predictions. `--force` is what makes `train.py` train again; without it, saved models are kept and you only redo the steps after training. The predictions for the two control tests and for the switching EK-SVSF aren't stored in the repo, to keep it small; the loop above writes them in a few minutes, and their results are in `results/conformal_results.csv`. Retrained networks won't match the saved ones exactly on another PyTorch version or computer.

Or open `notebooks/run_all.ipynb` in Colab. It keeps the repo and every result in Google Drive. By default it reuses everything already saved, including what comes with the repo. Set `RETRAIN = True` in the first cell to redo the work.

## Credits and licences

- Network architecture: [ahmedsalahacc/efficient-feature-attention-SoC-estimation](https://github.com/ahmedsalahacc/efficient-feature-attention-SoC-estimation), Apache License 2.0 (see `NOTICE` and `LICENSE-APACHE-2.0`). A. Abdulmaksoud and R. Ahmed, "Lightweight Feature-Based Attention Network for Li-Ion Battery SOC Estimation," IEEE ITEC+EATS 2025.
- Data: P. Kollmeyer, C. Vidal, M. Naguib, M. Skells, "LG 18650HG2 Li-ion Battery Data and Example Deep Neural Network xEV SOC Estimator Script," Mendeley Data V3, 2020, doi:10.17632/cp3473x7xv.3, CC BY 4.0 (the archive with the prepared files). The paper cites the raw data release, M. Naguib, "LG 18650HG2 Li-ion Battery Data," Mendeley Data, 2020, doi:10.17632/b5mj79w5w9.1. 1 Hz per-drive processing by MayankGangwal-code/ev-battery-soc-estimation (MIT).
- Everything else: MIT, © 2026 Nouran Mohamed El-Sayed.
