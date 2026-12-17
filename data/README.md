# Data

LG 18650HG2 Li-ion Battery Data and Example Deep Neural Network xEV SOC Estimator Script.
P. Kollmeyer, C. Vidal, M. Naguib, M. Skells, McMaster University. Mendeley Data V3 (2020),
doi:10.17632/cp3473x7xv.3. Licence: CC BY 4.0.

The files here are the 1 Hz processed version made by
[MayankGangwal-code/ev-battery-soc-estimation](https://github.com/MayankGangwal-code/ev-battery-soc-estimation)
(MIT licence), copied unchanged:

- `cycles/<temp>/<cycle>.csv`: `t_s`, `V` (V), `I` (A, charging positive), `T` (°C, cell surface), `Ah`, `SOC` (upstream definition, 1 + Ah / 2.78; this project recomputes the label as 1 + Ah / 3.0, the official definition)
- `cycles_index.csv`: one row per drive, with the train/test split used upstream and a `valid` flag
- `ocv/<temp>.csv`: OCV-SOC curves from the C/20 test (`ocv_discharge` is used by the EKF)
- `hppc/<temp>.csv`, `capacity.csv`: pulse-test and capacity results (not used here)

Excluded upstream (`valid == False`): 10degC/LA92 and n10degC/Mixed4 (logger gaps longer than 60 s),
25degC/HWFET and 40degC/Mixed4-8 (aborted tests). There is no Mixed3 at 0degC and 10degC. V, I and T are 1-second averages of the 10 Hz cycler data.

## Check against the official prepared files

The Mendeley archive also contains `LG_HG2_Prepared_Dataset_McMasterUniversity_Jan_2020`, the
files the SOC papers used (−10 to 25 °C only, drives concatenated). Applying the official
preparation (`src/socdata.py`: 500-sample moving averages, the archive's min-max limits,
SOC = 1 + Ah / 3.0) to `cycles/25degC/UDDS.csv` reproduces the start of
`04_TEST_LGHG2@25degC_Norm_(05_Inputs).mat` with mean absolute differences of 0.001-0.003
on the normalised V and I, under 0.0003 on the other inputs, and at most 0.0006 on SOC.
The 500-sample window and the 3.0 Ah capacity were found by fitting to that file.
