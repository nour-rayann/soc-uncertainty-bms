
**Neural network (5-model ensemble), clean sensors**

| | −20 °C (unseen) | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C (unseen) |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 5.80 | 2.14 | 1.21 | 0.97 | 0.88 | 12.69 |
| Split conformal: coverage / ± width | 29 % / ±1.8 | 56 % / ±1.8 | 87 % / ±1.8 | 95 % / ±1.8 | 97 % / ±1.8 | 1 % / ±1.8 |
| Ensemble ±1.645σ: coverage / ± width | 87 % / ±10.6 | 43 % / ±1.7 | 63 % / ±1.3 | 72 % / ±1.3 | 79 % / ±1.3 | 99 % / ±27.9 |
| Normalized conformal: coverage / ± width | 81 % / ±7.6 | 51 % / ±1.9 | 80 % / ±1.6 | 91 % / ±1.6 | 93 % / ±1.6 | 94 % / ±18.9 |
| Per-temperature: coverage / ± width | 90 % / ±9.6 | 88 % / ±3.0 | 83 % / ±1.6 | 91 % / ±1.5 | 77 % / ±1.1 | 87 % / ±18.9 |
| Split conformal: longest miss | 28 min | 19 min | 7 min | 3 min | 2 min | 250 min |
| Ensemble ±1.645σ: longest miss | 12 min | 21 min | 16 min | 6 min | 4 min | 46 s |
| Normalized conformal: longest miss | 15 min | 19 min | 15 min | 4 min | 2 min | 5 min |
| Per-temperature: longest miss | 12 min | 7 min | 16 min | 4 min | 3 min | 26 min |

**Neural network, biased current sensor**

| | −20 °C (unseen) | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C (unseen) |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 5.78 | 1.98 | 1.19 | 0.94 | 0.84 | 12.75 |
| Split conformal: coverage / ± width | 30 % / ±1.8 | 61 % / ±1.8 | 88 % / ±1.8 | 96 % / ±1.8 | 98 % / ±1.8 | 1 % / ±1.8 |
| Ensemble ±1.645σ: coverage / ± width | 88 % / ±10.5 | 49 % / ±1.7 | 67 % / ±1.3 | 76 % / ±1.3 | 82 % / ±1.3 | 98 % / ±27.9 |
| Normalized conformal: coverage / ± width | 81 % / ±7.6 | 60 % / ±1.9 | 83 % / ±1.6 | 92 % / ±1.6 | 95 % / ±1.6 | 94 % / ±18.9 |
| Per-temperature: coverage / ± width | 91 % / ±9.6 | 91 % / ±3.0 | 85 % / ±1.6 | 91 % / ±1.5 | 80 % / ±1.1 | 87 % / ±18.9 |
| Split conformal: longest miss | 28 min | 10 min | 15 min | 1 min | 2 min | 250 min |
| Ensemble ±1.645σ: longest miss | 14 min | 10 min | 17 min | 5 min | 4 min | 49 s |
| Normalized conformal: longest miss | 16 min | 14 min | 16 min | 3 min | 2 min | 5 min |
| Per-temperature: longest miss | 12 min | 8 min | 17 min | 3 min | 10 min | 29 min |

**Neural network, opposite sensor fault (gain -1 %, offset -50 mA)**

| | −20 °C (unseen) | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C (unseen) |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 5.84 | 2.35 | 1.29 | 1.04 | 0.93 | 12.64 |
| Split conformal: coverage / ± width | 27 % / ±1.8 | 49 % / ±1.8 | 84 % / ±1.8 | 93 % / ±1.8 | 96 % / ±1.8 | 1 % / ±1.8 |
| Ensemble ±1.645σ: coverage / ± width | 87 % / ±10.6 | 37 % / ±1.6 | 57 % / ±1.3 | 66 % / ±1.3 | 76 % / ±1.3 | 99 % / ±27.9 |
| Normalized conformal: coverage / ± width | 81 % / ±7.7 | 45 % / ±1.8 | 75 % / ±1.6 | 88 % / ±1.6 | 91 % / ±1.6 | 94 % / ±18.9 |
| Per-temperature: coverage / ± width | 90 % / ±9.6 | 81 % / ±3.0 | 78 % / ±1.6 | 87 % / ±1.5 | 75 % / ±1.1 | 88 % / ±18.9 |
| Split conformal: longest miss | 28 min | 33 min | 11 min | 4 min | 2 min | 253 min |
| Ensemble ±1.645σ: longest miss | 10 min | 27 min | 18 min | 7 min | 5 min | 49 s |
| Normalized conformal: longest miss | 15 min | 33 min | 9 min | 6 min | 3 min | 5 min |
| Per-temperature: longest miss | 12 min | 7 min | 11 min | 6 min | 4 min | 26 min |

**Basic EKF, clean sensors, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.38 | 0.85 | 0.49 | 0.45 | 0.36 | 0.28 |
| Own ±1.645σ: coverage / ± width | 26 % / ±0.4 | 49 % / ±0.4 | 81 % / ±0.5 | 57 % / ±0.4 | 39 % / ±0.3 | 54 % / ±0.2 |
| Conformal on σ: coverage / ± width | 50 % / ±0.8 | 83 % / ±0.9 | 94 % / ±1.1 | 89 % / ±0.8 | 94 % / ±0.6 | 97 % / ±0.5 |
| Per-temperature: coverage / ± width | 97 % / ±3.2 | 87 % / ±1.1 | 88 % / ±0.8 | 89 % / ±0.8 | 71 % / ±0.4 | 96 % / ±0.5 |
| Own ±1.645σ: longest miss | 54 min | 80 min | 31 min | 66 min | 70 min | 92 min |
| Conformal on σ: longest miss | 45 min | 40 min | 15 min | 16 min | 25 min | 7 min |
| Per-temperature: longest miss | 10 min | 39 min | 28 min | 16 min | 42 min | 10 min |

**Basic EKF, biased current sensor, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.40 | 1.24 | 1.11 | 1.07 | 1.05 | 0.78 |
| Own ±1.645σ: coverage / ± width | 16 % / ±0.4 | 12 % / ±0.4 | 30 % / ±0.6 | 21 % / ±0.4 | 7 % / ±0.3 | 9 % / ±0.2 |
| Conformal on σ: coverage / ± width | 47 % / ±0.8 | 38 % / ±1.0 | 60 % / ±1.2 | 40 % / ±0.8 | 20 % / ±0.6 | 33 % / ±0.5 |
| Per-temperature: coverage / ± width | 97 % / ±3.3 | 49 % / ±1.1 | 45 % / ±0.9 | 40 % / ±0.8 | 14 % / ±0.4 | 29 % / ±0.5 |
| Own ±1.645σ: longest miss | 67 min | 195 min | 203 min | 232 min | 250 min | 243 min |
| Conformal on σ: longest miss | 55 min | 122 min | 129 min | 216 min | 235 min | 228 min |
| Per-temperature: longest miss | 10 min | 101 min | 161 min | 216 min | 245 min | 233 min |

**Basic EKF, opposite sensor fault, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.59 | 1.35 | 1.05 | 1.04 | 0.51 | 0.44 |
| Own ±1.645σ: coverage / ± width | 19 % / ±0.4 | 25 % / ±0.4 | 36 % / ±0.6 | 23 % / ±0.3 | 41 % / ±0.3 | 34 % / ±0.2 |
| Conformal on σ: coverage / ± width | 50 % / ±0.8 | 54 % / ±1.0 | 64 % / ±1.2 | 47 % / ±0.8 | 63 % / ±0.6 | 65 % / ±0.5 |
| Per-temperature: coverage / ± width | 93 % / ±3.3 | 61 % / ±1.1 | 48 % / ±0.9 | 47 % / ±0.8 | 53 % / ±0.4 | 57 % / ±0.5 |
| Own ±1.645σ: longest miss | 94 min | 170 min | 182 min | 200 min | 196 min | 192 min |
| Conformal on σ: longest miss | 59 min | 106 min | 101 min | 171 min | 150 min | 168 min |
| Per-temperature: longest miss | 14 min | 85 min | 158 min | 171 min | 189 min | 176 min |

**Basic EKF, biased current sensor, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.33 | 1.19 | 1.06 | 1.10 | 1.05 | 0.78 |
| Own ±1.645σ: coverage / ± width | 18 % / ±0.4 | 14 % / ±0.4 | 29 % / ±0.5 | 15 % / ±0.4 | 6 % / ±0.3 | 9 % / ±0.2 |
| Conformal on σ: coverage / ± width | 49 % / ±0.8 | 38 % / ±0.9 | 59 % / ±1.1 | 38 % / ±0.8 | 20 % / ±0.6 | 33 % / ±0.5 |
| Per-temperature: coverage / ± width | 97 % / ±3.2 | 49 % / ±1.1 | 40 % / ±0.8 | 38 % / ±0.8 | 14 % / ±0.4 | 28 % / ±0.5 |
| Own ±1.645σ: longest miss | 62 min | 195 min | 206 min | 232 min | 250 min | 243 min |
| Conformal on σ: longest miss | 54 min | 136 min | 136 min | 218 min | 235 min | 228 min |
| Per-temperature: longest miss | 10 min | 106 min | 190 min | 218 min | 246 min | 233 min |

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

**Tuned 2-RC EKF, opposite sensor fault, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 2.96 | 1.74 | 0.80 | 1.10 | 0.27 | 0.43 |
| Own ±1.645σ: coverage / ± width | 72 % / ±2.3 | 31 % / ±0.7 | 71 % / ±0.9 | 26 % / ±0.2 | 89 % / ±0.5 | 43 % / ±0.3 |
| Conformal on σ: coverage / ± width | 93 % / ±4.3 | 50 % / ±1.2 | 96 % / ±1.6 | 35 % / ±0.4 | 98 % / ±0.9 | 90 % / ±0.6 |
| Per-temperature: coverage / ± width | 59 % / ±1.8 | 47 % / ±1.2 | 83 % / ±1.1 | 39 % / ±0.5 | 92 % / ±0.5 | 97 % / ±0.8 |
| Own ±1.645σ: longest miss | 65 min | 176 min | 36 min | 204 min | 12 min | 70 min |
| Conformal on σ: longest miss | 19 min | 128 min | 13 min | 191 min | 6 min | 10 min |
| Per-temperature: longest miss | 73 min | 142 min | 21 min | 185 min | 8 min | 7 min |

**Tuned 2-RC EKF, biased current sensor, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.08 | 1.30 | 0.75 | 1.10 | 0.67 | 0.52 |
| Own ±1.645σ: coverage / ± width | 95 % / ±2.3 | 27 % / ±0.6 | 68 % / ±0.8 | 16 % / ±0.2 | 37 % / ±0.5 | 37 % / ±0.3 |
| Conformal on σ: coverage / ± width | 100 % / ±4.3 | 45 % / ±1.0 | 99 % / ±1.5 | 28 % / ±0.4 | 91 % / ±0.9 | 76 % / ±0.6 |
| Per-temperature: coverage / ± width | 91 % / ±1.8 | 43 % / ±1.0 | 87 % / ±1.0 | 30 % / ±0.5 | 43 % / ±0.5 | 96 % / ±0.8 |
| Own ±1.645σ: longest miss | 11 min | 156 min | 76 min | 240 min | 65 min | 71 min |
| Conformal on σ: longest miss | 0 s | 124 min | 6 min | 233 min | 12 min | 41 min |
| Per-temperature: longest miss | 19 min | 126 min | 40 min | 229 min | 63 min | 7 min |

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

**SVSF, opposite sensor fault, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 3.27 | 3.91 | 1.95 | 1.47 | 0.96 | 0.91 |
| Own ±1.645σ: coverage / ± width | 100 % / ±11.4 | 78 % / ±5.1 | 83 % / ±2.6 | 77 % / ±1.9 | 60 % / ±0.9 | 85 % / ±1.2 |
| Conformal on σ: coverage / ± width | 100 % / ±20.7 | 89 % / ±9.3 | 94 % / ±4.7 | 96 % / ±3.5 | 94 % / ±1.7 | 98 % / ±2.2 |
| Per-temperature: coverage / ± width | 100 % / ±12.0 | 92 % / ±10.4 | 93 % / ±4.3 | 98 % / ±4.0 | 89 % / ±1.4 | 91 % / ±1.4 |
| Own ±1.645σ: longest miss | 0 s | 54 min | 20 min | 29 min | 36 min | 17 min |
| Conformal on σ: longest miss | 0 s | 26 min | 8 min | 4 min | 9 min | 6 min |
| Per-temperature: longest miss | 0 s | 20 min | 17 min | 2 min | 10 min | 8 min |

**SVSF, biased current sensor, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 2.80 | 1.91 | 1.67 | 1.26 | 0.78 | 0.70 |
| Own ±1.645σ: coverage / ± width | 91 % / ±7.6 | 48 % / ±0.8 | 76 % / ±1.6 | 76 % / ±1.2 | 69 % / ±0.8 | 91 % / ±1.1 |
| Conformal on σ: coverage / ± width | 96 % / ±13.8 | 68 % / ±1.5 | 91 % / ±2.8 | 90 % / ±2.2 | 94 % / ±1.5 | 98 % / ±2.1 |
| Per-temperature: coverage / ± width | 91 % / ±8.0 | 76 % / ±1.6 | 90 % / ±2.6 | 94 % / ±2.5 | 92 % / ±1.2 | 94 % / ±1.3 |
| Own ±1.645σ: longest miss | 6 min | 77 min | 23 min | 18 min | 27 min | 9 min |
| Conformal on σ: longest miss | 2 min | 38 min | 17 min | 13 min | 8 min | 5 min |
| Per-temperature: longest miss | 6 min | 37 min | 18 min | 6 min | 9 min | 8 min |

**EK-SVSF, tuned for RMSE, clean sensors, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.42 | 0.92 | 0.49 | 0.34 | 0.43 | 0.33 |
| Own ±1.645σ: coverage / ± width | 1 % / ±0.4 | 69 % / ±0.6 | 88 % / ±0.8 | 86 % / ±0.5 | 76 % / ±0.5 | 91 % / ±0.5 |
| Conformal on σ: coverage / ± width | 25 % / ±0.6 | 81 % / ±0.8 | 97 % / ±1.2 | 93 % / ±0.8 | 93 % / ±0.8 | 97 % / ±0.7 |
| Per-temperature: coverage / ± width | 26 % / ±0.6 | 86 % / ±1.0 | 93 % / ±1.0 | 85 % / ±0.5 | 93 % / ±0.7 | 96 % / ±0.6 |
| Own ±1.645σ: longest miss | 136 min | 41 min | 20 min | 24 min | 27 min | 12 min |
| Conformal on σ: longest miss | 136 min | 39 min | 13 min | 14 min | 8 min | 7 min |
| Per-temperature: longest miss | 136 min | 38 min | 18 min | 24 min | 8 min | 7 min |

**EK-SVSF, tuned for RMSE, biased current sensor, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.09 | 1.55 | 0.83 | 1.21 | 0.63 | 0.51 |
| Own ±1.645σ: coverage / ± width | 46 % / ±0.4 | 32 % / ±0.7 | 68 % / ±0.9 | 39 % / ±0.6 | 44 % / ±0.5 | 59 % / ±0.5 |
| Conformal on σ: coverage / ± width | 58 % / ±0.5 | 42 % / ±1.0 | 95 % / ±1.4 | 51 % / ±0.9 | 78 % / ±0.8 | 92 % / ±0.8 |
| Per-temperature: coverage / ± width | 60 % / ±0.6 | 49 % / ±1.2 | 85 % / ±1.1 | 39 % / ±0.6 | 75 % / ±0.8 | 82 % / ±0.7 |
| Own ±1.645σ: longest miss | 109 min | 133 min | 73 min | 199 min | 61 min | 58 min |
| Conformal on σ: longest miss | 102 min | 121 min | 14 min | 182 min | 26 min | 18 min |
| Per-temperature: longest miss | 99 min | 115 min | 36 min | 199 min | 27 min | 44 min |

**EK-SVSF, tuned for RMSE, opposite sensor fault, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 1.90 | 1.74 | 0.80 | 1.33 | 0.32 | 0.27 |
| Own ±1.645σ: coverage / ± width | 1 % / ±0.4 | 31 % / ±0.7 | 71 % / ±0.9 | 37 % / ±0.6 | 87 % / ±0.5 | 91 % / ±0.5 |
| Conformal on σ: coverage / ± width | 7 % / ±0.5 | 42 % / ±1.0 | 89 % / ±1.3 | 50 % / ±0.9 | 95 % / ±0.8 | 96 % / ±0.7 |
| Per-temperature: coverage / ± width | 9 % / ±0.6 | 47 % / ±1.2 | 83 % / ±1.1 | 36 % / ±0.6 | 95 % / ±0.7 | 95 % / ±0.7 |
| Own ±1.645σ: longest miss | 135 min | 176 min | 36 min | 197 min | 12 min | 17 min |
| Conformal on σ: longest miss | 135 min | 152 min | 18 min | 178 min | 8 min | 8 min |
| Per-temperature: longest miss | 135 min | 142 min | 21 min | 201 min | 8 min | 12 min |

**EK-SVSF, tuned for RMSE, biased current sensor, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 0.98 | 1.30 | 0.75 | 1.24 | 0.66 | 0.53 |
| Own ±1.645σ: coverage / ± width | 38 % / ±0.4 | 27 % / ±0.6 | 68 % / ±0.8 | 41 % / ±0.5 | 39 % / ±0.5 | 53 % / ±0.5 |
| Conformal on σ: coverage / ± width | 48 % / ±0.6 | 40 % / ±0.9 | 97 % / ±1.2 | 51 % / ±0.8 | 73 % / ±0.8 | 89 % / ±0.7 |
| Per-temperature: coverage / ± width | 50 % / ±0.6 | 43 % / ±1.0 | 87 % / ±1.0 | 41 % / ±0.5 | 68 % / ±0.7 | 77 % / ±0.6 |
| Own ±1.645σ: longest miss | 85 min | 156 min | 76 min | 199 min | 64 min | 68 min |
| Conformal on σ: longest miss | 78 min | 133 min | 8 min | 186 min | 26 min | 34 min |
| Per-temperature: longest miss | 76 min | 126 min | 40 min | 200 min | 28 min | 56 min |

**EK-SVSF, required to switch, clean sensors, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 9.61 | 2.77 | 1.22 | 0.92 | 0.77 | 0.55 |
| Own ±1.645σ: coverage / ± width | 30 % / ±3.3 | 46 % / ±1.0 | 79 % / ±1.1 | 72 % / ±0.8 | 46 % / ±0.6 | 56 % / ±0.5 |
| Conformal on σ: coverage / ± width | 66 % / ±7.7 | 81 % / ±2.4 | 96 % / ±2.6 | 97 % / ±1.9 | 98 % / ±1.5 | 98 % / ±1.2 |
| Per-temperature: coverage / ± width | 67 % / ±7.9 | 84 % / ±3.3 | 96 % / ±2.6 | 95 % / ±1.6 | 80 % / ±1.0 | 98 % / ±1.0 |
| Own ±1.645σ: longest miss | 94 min | 50 min | 19 min | 33 min | 67 min | 65 min |
| Conformal on σ: longest miss | 71 min | 25 min | 6 min | 8 min | 7 min | 6 min |
| Per-temperature: longest miss | 71 min | 18 min | 6 min | 10 min | 39 min | 6 min |

**EK-SVSF, required to switch, biased current sensor, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 9.98 | 2.74 | 1.28 | 1.14 | 0.82 | 0.68 |
| Own ±1.645σ: coverage / ± width | 27 % / ±3.4 | 44 % / ±1.0 | 67 % / ±1.1 | 45 % / ±0.9 | 51 % / ±0.7 | 51 % / ±0.6 |
| Conformal on σ: coverage / ± width | 59 % / ±7.8 | 81 % / ±2.4 | 96 % / ±2.6 | 74 % / ±2.1 | 91 % / ±1.6 | 91 % / ±1.3 |
| Per-temperature: coverage / ± width | 60 % / ±8.0 | 84 % / ±3.2 | 96 % / ±2.7 | 71 % / ±1.8 | 77 % / ±1.1 | 84 % / ±1.1 |
| Own ±1.645σ: longest miss | 106 min | 66 min | 56 min | 125 min | 46 min | 109 min |
| Conformal on σ: longest miss | 71 min | 23 min | 6 min | 94 min | 23 min | 21 min |
| Per-temperature: longest miss | 71 min | 18 min | 6 min | 102 min | 34 min | 28 min |

**EK-SVSF, required to switch, opposite sensor fault, start at 90 %**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 9.04 | 2.83 | 1.39 | 1.22 | 0.76 | 0.55 |
| Own ±1.645σ: coverage / ± width | 34 % / ±3.5 | 45 % / ±1.1 | 70 % / ±1.1 | 41 % / ±0.9 | 47 % / ±0.6 | 67 % / ±0.5 |
| Conformal on σ: coverage / ± width | 74 % / ±8.1 | 80 % / ±2.5 | 95 % / ±2.6 | 75 % / ±2.1 | 96 % / ±1.4 | 97 % / ±1.2 |
| Per-temperature: coverage / ± width | 75 % / ±8.2 | 84 % / ±3.3 | 96 % / ±2.7 | 72 % / ±1.8 | 90 % / ±1.0 | 96 % / ±1.1 |
| Own ±1.645σ: longest miss | 92 min | 35 min | 23 min | 134 min | 38 min | 40 min |
| Conformal on σ: longest miss | 68 min | 27 min | 6 min | 85 min | 7 min | 7 min |
| Per-temperature: longest miss | 68 min | 19 min | 5 min | 93 min | 15 min | 11 min |

**EK-SVSF, required to switch, biased current sensor, known start**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| RMSE (% SOC) | 9.98 | 2.74 | 1.22 | 1.12 | 0.81 | 0.67 |
| Own ±1.645σ: coverage / ± width | 27 % / ±3.4 | 44 % / ±1.0 | 70 % / ±1.1 | 42 % / ±0.8 | 51 % / ±0.7 | 49 % / ±0.5 |
| Conformal on σ: coverage / ± width | 59 % / ±7.8 | 81 % / ±2.4 | 96 % / ±2.6 | 74 % / ±1.9 | 91 % / ±1.5 | 91 % / ±1.3 |
| Per-temperature: coverage / ± width | 60 % / ±8.0 | 84 % / ±3.2 | 96 % / ±2.6 | 71 % / ±1.7 | 76 % / ±1.1 | 84 % / ±1.1 |
| Own ±1.645σ: longest miss | 106 min | 66 min | 56 min | 126 min | 46 min | 109 min |
| Conformal on σ: longest miss | 71 min | 24 min | 6 min | 94 min | 23 min | 23 min |
| Per-temperature: longest miss | 71 min | 18 min | 6 min | 102 min | 34 min | 29 min |

**Share of seconds in which the EK-SVSF used the SVSF gain (%)**

| | −20 °C | −10 °C | 0 °C | 10 °C | 25 °C | 40 °C |
|---|---|---|---|---|---|---|
| tuned for RMSE, clean sensors, known start | 0.0 | 0.0 | 0.0 | 0.3 | 0.0 | 0.0 |
| tuned for RMSE, biased current sensor, start at 90 % | 0.0 | 0.0 | 0.0 | 0.4 | 0.0 | 0.0 |
| tuned for RMSE, opposite sensor fault, start at 90 % | 0.0 | 0.0 | 0.0 | 0.3 | 0.1 | 0.0 |
| tuned for RMSE, biased current sensor, known start | 0.0 | 0.0 | 0.0 | 0.5 | 0.0 | 0.0 |
| required to switch, clean sensors, known start | 16.3 | 7.0 | 5.3 | 4.7 | 7.3 | 4.5 |
| required to switch, biased current sensor, start at 90 % | 16.1 | 6.9 | 5.3 | 5.0 | 7.8 | 5.0 |
| required to switch, opposite sensor fault, start at 90 % | 16.6 | 7.1 | 5.4 | 4.8 | 7.1 | 4.9 |
| required to switch, biased current sensor, known start | 16.1 | 6.9 | 5.2 | 4.9 | 7.9 | 4.9 |

**Estimator restarted in the middle of a drive, first 500 s (neural network, normalized conformal)**

| Temperature | Case | RMSE (% SOC) | Coverage |
|---|---|---|---|
| −10 °C | normal | 1.64 | 56 % |
| −10 °C | restart | 3.11 | 49 % |
| 0 °C | normal | 1.12 | 79 % |
| 0 °C | restart | 2.72 | 54 % |
| 10 °C | normal | 0.99 | 92 % |
| 10 °C | restart | 1.98 | 55 % |
| 25 °C | normal | 0.77 | 98 % |
| 25 °C | restart | 1.15 | 88 % |

**Pooled**

- ensemble RMSE over the four seen temperatures: 1.39 %
- single-model RMSE over the four seen temperatures, 5 seeds: 1.68, 1.58, 1.61, 1.77, 1.59 %
- single-model RMSE at 25 °C, 5 seeds: 1.19, 1.06, 1.11, 1.42, 1.08 %
- split conformal, seen temperatures: per-temperature coverage 56, 87, 95, 97 %
- mean ensemble spread by temperature (% SOC): −20 °C (unseen) 6.42, −10 °C 1.00, 0 °C 0.78, 10 °C 0.80, 25 °C 0.78, 40 °C (unseen) 16.95
- t25 stress test (trained at 25 °C only): RMSE at other temperatures 22, 21, 20, 8, 27 %; mean spread 48, 51, 50, 36, 28 %
- conformal constants (lab): split q = ±1.83 % SOC; normalized q = 1.069, eps = 0.731 % SOC; calibration samples 57056
