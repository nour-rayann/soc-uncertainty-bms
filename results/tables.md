
**Neural network (5-model ensemble), clean sensors**

| | −20 °C (unseen) | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C (unseen) |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 5.80 | 2.14 | 1.21 | 0.97 | 0.88 | 12.69 |
| Split conformal: coverage / ± width | 29 % / ±1.8 | 56 % / ±1.8 | 87 % / ±1.8 | 95 % / ±1.8 | 97 % / ±1.8 | 1 % / ±1.8 |
| Ensemble ±1.645σ: coverage / ± width | 85 % / ±9.4 | 39 % / ±1.5 | 58 % / ±1.2 | 66 % / ±1.2 | 74 % / ±1.1 | 97 % / ±24.9 |
| Normalized conformal: coverage / ± width | 81 % / ±7.6 | 51 % / ±1.9 | 80 % / ±1.6 | 91 % / ±1.6 | 93 % / ±1.6 | 94 % / ±18.9 |
| Per-temperature: coverage / ± width | 90 % / ±9.6 | 88 % / ±3.0 | 83 % / ±1.6 | 91 % / ±1.5 | 77 % / ±1.1 | 87 % / ±18.9 |
| Split conformal: longest miss | 28 min | 19 min | 7 min | 3 min | 2 min | 250 min |
| Ensemble ±1.645σ: longest miss | 14 min | 26 min | 17 min | 7 min | 5 min | 3 min |
| Normalized conformal: longest miss | 15 min | 19 min | 15 min | 4 min | 2 min | 5 min |
| Per-temperature: longest miss | 12 min | 7 min | 16 min | 4 min | 3 min | 26 min |

**Neural network, biased current sensor**

| | −20 °C (unseen) | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C (unseen) |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 5.78 | 1.98 | 1.19 | 0.94 | 0.84 | 12.75 |
| Split conformal: coverage / ± width | 30 % / ±1.8 | 61 % / ±1.8 | 88 % / ±1.8 | 96 % / ±1.8 | 98 % / ±1.8 | 1 % / ±1.8 |
| Ensemble ±1.645σ: coverage / ± width | 84 % / ±9.4 | 46 % / ±1.5 | 63 % / ±1.2 | 71 % / ±1.2 | 77 % / ±1.2 | 97 % / ±24.9 |
| Normalized conformal: coverage / ± width | 81 % / ±7.6 | 60 % / ±1.9 | 83 % / ±1.6 | 92 % / ±1.6 | 95 % / ±1.6 | 94 % / ±18.9 |
| Per-temperature: coverage / ± width | 91 % / ±9.6 | 91 % / ±3.0 | 85 % / ±1.6 | 91 % / ±1.5 | 80 % / ±1.1 | 87 % / ±18.9 |
| Split conformal: longest miss | 28 min | 10 min | 15 min | 1 min | 2 min | 250 min |
| Ensemble ±1.645σ: longest miss | 14 min | 20 min | 17 min | 5 min | 4 min | 3 min |
| Normalized conformal: longest miss | 16 min | 14 min | 16 min | 3 min | 2 min | 5 min |
| Per-temperature: longest miss | 12 min | 8 min | 17 min | 3 min | 10 min | 29 min |

**EKF, clean sensors, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.38 | 0.85 | 0.49 | 0.45 | 0.36 | 0.28 |
| EKF's own ±1.645σ: coverage / ± width | 26 % / ±0.4 | 49 % / ±0.4 | 81 % / ±0.5 | 57 % / ±0.4 | 39 % / ±0.3 | 54 % / ±0.2 |
| Conformal on EKF σ: coverage / ± width | 50 % / ±0.8 | 83 % / ±0.9 | 94 % / ±1.1 | 89 % / ±0.8 | 94 % / ±0.6 | 97 % / ±0.5 |
| Per-temperature: coverage / ± width | 97 % / ±3.2 | 87 % / ±1.1 | 88 % / ±0.8 | 89 % / ±0.8 | 71 % / ±0.4 | 96 % / ±0.5 |
| EKF's own ±1.645σ: longest miss | 54 min | 80 min | 31 min | 66 min | 70 min | 92 min |
| Conformal on EKF σ: longest miss | 45 min | 40 min | 15 min | 16 min | 25 min | 7 min |
| Per-temperature: longest miss | 10 min | 39 min | 28 min | 16 min | 42 min | 10 min |

**EKF, biased current sensor, start at 90 % instead of 100 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.40 | 1.24 | 1.11 | 1.07 | 1.05 | 0.78 |
| EKF's own ±1.645σ: coverage / ± width | 16 % / ±0.4 | 12 % / ±0.4 | 30 % / ±0.6 | 21 % / ±0.4 | 7 % / ±0.3 | 9 % / ±0.2 |
| Conformal on EKF σ: coverage / ± width | 47 % / ±0.8 | 38 % / ±1.0 | 60 % / ±1.2 | 40 % / ±0.8 | 20 % / ±0.6 | 33 % / ±0.5 |
| Per-temperature: coverage / ± width | 97 % / ±3.3 | 49 % / ±1.1 | 45 % / ±0.9 | 40 % / ±0.8 | 14 % / ±0.4 | 29 % / ±0.5 |
| EKF's own ±1.645σ: longest miss | 67 min | 195 min | 203 min | 232 min | 250 min | 243 min |
| Conformal on EKF σ: longest miss | 55 min | 122 min | 129 min | 216 min | 235 min | 228 min |
| Per-temperature: longest miss | 10 min | 101 min | 161 min | 216 min | 245 min | 233 min |

**Tuned 2-RC EKF, clean sensors, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.67 | 0.92 | 0.49 | 0.44 | 0.44 | 0.47 |
| Own ±1.645σ: coverage / ± width | 84 % / ±2.3 | 69 % / ±0.6 | 88 % / ±0.8 | 50 % / ±0.2 | 74 % / ±0.5 | 40 % / ±0.3 |
| Conformal on σ: coverage / ± width | 100 % / ±4.3 | 87 % / ±1.0 | 98 % / ±1.5 | 75 % / ±0.4 | 96 % / ±0.9 | 83 % / ±0.6 |
| Per-temperature: coverage / ± width | 77 % / ±1.8 | 86 % / ±1.0 | 93 % / ±1.0 | 82 % / ±0.5 | 79 % / ±0.5 | 96 % / ±0.8 |
| Own ±1.645σ: longest miss | 21 min | 41 min | 20 min | 68 min | 27 min | 71 min |
| Conformal on σ: longest miss | 0 s | 38 min | 8 min | 34 min | 6 min | 28 min |
| Per-temperature: longest miss | 44 min | 38 min | 18 min | 30 min | 25 min | 7 min |

**Tuned 2-RC EKF, biased current sensor, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.05 | 1.55 | 0.83 | 1.10 | 0.65 | 0.52 |
| Own ±1.645σ: coverage / ± width | 95 % / ±2.3 | 32 % / ±0.7 | 68 % / ±0.9 | 18 % / ±0.2 | 39 % / ±0.5 | 37 % / ±0.3 |
| Conformal on σ: coverage / ± width | 100 % / ±4.3 | 51 % / ±1.3 | 98 % / ±1.7 | 29 % / ±0.4 | 91 % / ±0.9 | 76 % / ±0.6 |
| Per-temperature: coverage / ± width | 91 % / ±1.8 | 49 % / ±1.2 | 85 % / ±1.1 | 30 % / ±0.5 | 44 % / ±0.5 | 96 % / ±0.8 |
| Own ±1.645σ: longest miss | 11 min | 133 min | 73 min | 240 min | 62 min | 71 min |
| Conformal on σ: longest miss | 0 s | 112 min | 7 min | 233 min | 12 min | 41 min |
| Per-temperature: longest miss | 19 min | 115 min | 36 min | 228 min | 59 min | 7 min |

**SVSF, clean sensors, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 2.78 | 1.88 | 1.68 | 1.28 | 0.83 | 0.76 |
| Own ±1.645σ: coverage / ± width | 90 % / ±7.6 | 60 % / ±0.8 | 78 % / ±1.6 | 74 % / ±1.2 | 62 % / ±0.8 | 87 % / ±1.1 |
| Conformal on σ: coverage / ± width | 96 % / ±13.8 | 74 % / ±1.5 | 91 % / ±2.8 | 92 % / ±2.2 | 94 % / ±1.5 | 98 % / ±2.1 |
| Per-temperature: coverage / ± width | 91 % / ±8.0 | 77 % / ±1.7 | 90 % / ±2.6 | 95 % / ±2.5 | 90 % / ±1.2 | 94 % / ±1.3 |
| Own ±1.645σ: longest miss | 6 min | 49 min | 26 min | 19 min | 33 min | 9 min |
| Conformal on σ: longest miss | 2 min | 47 min | 17 min | 13 min | 8 min | 6 min |
| Per-temperature: longest miss | 6 min | 38 min | 17 min | 7 min | 9 min | 8 min |

**SVSF, biased current sensor, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 3.32 | 3.83 | 2.02 | 1.50 | 0.87 | 0.80 |
| Own ±1.645σ: coverage / ± width | 100 % / ±11.4 | 90 % / ±5.8 | 79 % / ±2.7 | 79 % / ±2.0 | 71 % / ±0.9 | 91 % / ±1.2 |
| Conformal on σ: coverage / ± width | 100 % / ±20.7 | 97 % / ±10.5 | 93 % / ±4.9 | 93 % / ±3.6 | 95 % / ±1.7 | 98 % / ±2.2 |
| Per-temperature: coverage / ± width | 100 % / ±12.0 | 97 % / ±11.7 | 92 % / ±4.5 | 96 % / ±4.1 | 92 % / ±1.4 | 94 % / ±1.4 |
| Own ±1.645σ: longest miss | 0 s | 18 min | 23 min | 18 min | 27 min | 9 min |
| Conformal on σ: longest miss | 0 s | 13 min | 17 min | 11 min | 8 min | 5 min |
| Per-temperature: longest miss | 0 s | 12 min | 18 min | 5 min | 9 min | 8 min |

**EK-SVSF, clean sensors, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.42 | 0.92 | 0.49 | 0.34 | 0.43 | 0.33 |
| Own ±1.645σ: coverage / ± width | 1 % / ±0.4 | 69 % / ±0.6 | 88 % / ±0.8 | 86 % / ±0.5 | 76 % / ±0.5 | 91 % / ±0.5 |
| Conformal on σ: coverage / ± width | 25 % / ±0.6 | 81 % / ±0.8 | 97 % / ±1.2 | 93 % / ±0.8 | 93 % / ±0.8 | 97 % / ±0.7 |
| Per-temperature: coverage / ± width | 26 % / ±0.6 | 86 % / ±1.0 | 93 % / ±1.0 | 85 % / ±0.5 | 93 % / ±0.7 | 96 % / ±0.6 |
| Own ±1.645σ: longest miss | 136 min | 41 min | 20 min | 24 min | 27 min | 12 min |
| Conformal on σ: longest miss | 136 min | 39 min | 13 min | 14 min | 8 min | 7 min |
| Per-temperature: longest miss | 136 min | 38 min | 18 min | 24 min | 8 min | 7 min |

**EK-SVSF, biased current sensor, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.09 | 1.55 | 0.83 | 1.21 | 0.63 | 0.51 |
| Own ±1.645σ: coverage / ± width | 46 % / ±0.4 | 32 % / ±0.7 | 68 % / ±0.9 | 39 % / ±0.6 | 44 % / ±0.5 | 59 % / ±0.5 |
| Conformal on σ: coverage / ± width | 58 % / ±0.5 | 42 % / ±1.0 | 95 % / ±1.4 | 51 % / ±0.9 | 78 % / ±0.8 | 92 % / ±0.8 |
| Per-temperature: coverage / ± width | 60 % / ±0.6 | 49 % / ±1.2 | 85 % / ±1.1 | 39 % / ±0.6 | 75 % / ±0.8 | 82 % / ±0.7 |
| Own ±1.645σ: longest miss | 109 min | 133 min | 73 min | 199 min | 61 min | 58 min |
| Conformal on σ: longest miss | 102 min | 121 min | 14 min | 182 min | 26 min | 18 min |
| Per-temperature: longest miss | 99 min | 115 min | 36 min | 199 min | 27 min | 44 min |

**Pooled**

- ensemble RMSE over the four seen temperatures: 1.39 %
- single-model RMSE over the four seen temperatures, 5 seeds: 1.68, 1.58, 1.61, 1.77, 1.59 %
- single-model RMSE at 25 °C, 5 seeds: 1.19, 1.06, 1.11, 1.42, 1.08 %
- split conformal, seen temperatures: per-temperature coverage 56, 87, 95, 97 %
- mean ensemble spread by temperature (% SOC): −20 °C (unseen) 5.74, −10 °C 0.90, 0 °C 0.70, 10 °C 0.71, 25 °C 0.70, 40 °C (unseen) 15.16
- t25 stress test (trained at 25 °C only): RMSE at other temperatures 22, 21, 20, 8, 27 %; mean spread 43, 46, 45, 32, 25 %
- conformal constants (lab): split q = ±1.83 % SOC; normalized q = 1.195, eps = 0.653 % SOC; calibration samples 57056
