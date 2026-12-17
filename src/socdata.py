"""Loading the LG 18650HG2 drive cycles and building the model inputs.

Data: LG 18650HG2 Li-ion Battery Data (Kollmeyer, Vidal, Naguib, Skells, McMaster
University; Mendeley Data, doi:10.17632/cp3473x7xv.3, CC BY 4.0), as resampled to
1 Hz by github.com/MayankGangwal-code/ev-battery-soc-estimation (MIT). See data/README.md.

Preprocessing follows the official prepared dataset that ships with the McMaster data
(LG_HG2_Prepared_Dataset_McMasterUniversity_Jan_2020), which the lightweight attention
SOC estimator (Abdulmaksoud & Ahmed, ITEC 2025) was trained and tested on:
  - 1 Hz samples (the 1 Hz resample used here matches the official files within a few mV)
  - inputs V, I, T and trailing 500-sample moving averages of V and I
  - fixed min-max normalisation with the official limits (LGHG2_Min_Max_25degC_to_n10degC.mat)
  - SOC = 1 + Ah / 3.0 Ah (nominal capacity), checked against the official test files
"""
from __future__ import annotations

import zlib
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
TEMPS = ["n20degC", "n10degC", "0degC", "10degC", "25degC", "40degC"]
TEMP_C = {"n20degC": -20, "n10degC": -10, "0degC": 0, "10degC": 10, "25degC": 25, "40degC": 40}
TEST_CYCLES = ["UDDS", "LA92", "US06", "HWFET"]
WINDOW_S = 500  # official moving-average window (found by matching the official test files)
C_LABEL = 3.0   # Ah, nominal capacity used for the official SOC label
C_DATA = 2.78   # Ah, capacity behind the upstream 1 Hz files' SOC and OCV axis
# official normalisation limits for V (V), I (A), T (degC); averages use the V and I limits
OFFICIAL_MIN = [2.7964548, -18.09715374, -10.30473094]
OFFICIAL_MAX = [4.23207256, 5.99961, 26.81543]
FEATURES = ["V", "I", "T", "V_avg", "I_avg"]


def index() -> pd.DataFrame:
    df = pd.read_csv(DATA / "cycles_index.csv")
    return df[df["valid"]]


# Realistic BMS current sensor for the "sensor" test condition: 1 % gain error, +50 mA
# offset and 20 mA white noise (fixed seed). Calibration and training stay clean.
SENSOR = {"gain": 1.01, "offset_a": 0.05, "noise_a": 0.02}
# The opposite fault. The filters are tuned on SENSOR, so this one is new to them.
FLIPPED = {"gain": 0.99, "offset_a": -0.05, "noise_a": 0.02}
# Test conditions: (sensor fault, starting SOC, starting SOC variance). The networks only
# see the sensor fault; the last two apply to the filters.
CONDITIONS = {
    "": (None, 1.0, 1e-4),             # clean sensor, known start
    "sensor": (SENSOR, 0.9, 0.01),     # faulty sensor, wrong start, and told to be unsure of it
    "flipped": (FLIPPED, 0.9, 0.01),   # opposite fault, same wrong start
    "sensoronly": (SENSOR, 1.0, 1e-4), # faulty sensor only: separates the fault from the start
}


def condition(argv) -> str:
    """Read the test condition from the command line: --sensor, --flipped or --sensoronly."""
    return next((c for c in CONDITIONS if c and f"--{c}" in argv), "")


def load(temp: str, cycle: str, sensor: dict | None = None) -> pd.DataFrame:
    df = pd.read_csv(DATA / "cycles" / temp / f"{cycle}.csv")
    if sensor:
        rng = np.random.default_rng(zlib.crc32(f"{temp}/{cycle}".encode()))
        df["I"] = sensor["gain"] * df["I"] + sensor["offset_a"] + rng.normal(0, sensor["noise_a"], len(df))
    df["SOC"] = 1.0 + df["Ah"] / C_LABEL       # label (official definition)
    df["SOC_data"] = 1.0 + df["Ah"] / C_DATA   # same charge on the OCV curves' scale (filters)
    # causal moving averages: only past samples, as a BMS would have
    df["V_avg"] = df["V"].rolling(WINDOW_S, min_periods=1).mean()
    df["I_avg"] = df["I"].rolling(WINDOW_S, min_periods=1).mean()
    df["temp"], df["cycle"] = temp, cycle
    return df


def cycles(temps, names) -> list[tuple[str, str]]:
    ix = index()
    ix = ix[ix["temp"].isin(temps) & ix["cycle"].isin(names)]
    return list(zip(ix["temp"], ix["cycle"]))


def calib_cycles(temp: str) -> list[str]:
    """Cycles used for conformal calibration at a temperature: Mixed7-8, or, at 40 degC
    (where Mixed4-8 were aborted), Mixed3, the last valid Mixed cycle."""
    ok = set(index().query("temp == @temp")["cycle"])
    c = [m for m in ["Mixed7", "Mixed8"] if m in ok]
    return c or ["Mixed3"]


def val_cycle(temp: str) -> str:
    return "Mixed6" if temp != "40degC" else "Mixed2"


def frame(pairs) -> pd.DataFrame:
    return pd.concat([load(t, c) for t, c in pairs], ignore_index=True)


def to_label(soc_data, sigma=None):
    """Convert an SOC on the upstream 2.78 Ah scale (used by the filters' OCV curves) to the
    official 3.0 Ah label scale."""
    out = 1.0 - (1.0 - soc_data) * C_DATA / C_LABEL
    return out if sigma is None else (out, sigma * C_DATA / C_LABEL)


class Scaler:
    """Min-max scaling. official() uses the fixed limits of the official prepared dataset;
    at -20 and 40 degC the temperature input falls outside [0, 1], as it would in a car."""

    @classmethod
    def official(cls) -> "Scaler":
        s = cls()
        s.lo = np.array(OFFICIAL_MIN + OFFICIAL_MIN[:2])
        s.hi = np.array(OFFICIAL_MAX + OFFICIAL_MAX[:2])
        return s

    def fit(self, X: np.ndarray) -> "Scaler":
        self.lo, self.hi = X.min(0), X.max(0)
        return self

    def __call__(self, X: np.ndarray) -> np.ndarray:
        return (X - self.lo) / (self.hi - self.lo)

    def state(self) -> dict:
        return {"lo": self.lo.tolist(), "hi": self.hi.tolist()}
