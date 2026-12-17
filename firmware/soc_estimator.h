#pragma once

typedef struct {
    float soc;    /* ensemble mean, 0..1 */
    float lo, hi; /* 90 % conformal band, clipped to 0..1 */
    float spread; /* ensemble standard deviation; a large value means "outside what I was trained on" */
} soc_band_t;

void soc_reset(void);
/* one sample per second: terminal voltage (V), current (A, charging positive), cell temperature (degC).
 * A NaN or infinite reading is replaced by the last valid one. Until every sensor has given a valid
 * reading, the result is "unknown": soc 0.5 with the band 0..1. The caller should still count bad
 * readings and raise a fault if they continue: a held value looks normal in the output. */
soc_band_t soc_step(float voltage, float current, float temperature);
/* same, with precomputed inputs {V, I, T, V_avg, I_avg} */
soc_band_t soc_estimate(const float in[5]);
