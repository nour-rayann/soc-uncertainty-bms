/*
 * SOC estimate with a 90 % conformal band, for a microcontroller BMS.
 *
 * Five copies of the 1,713-parameter feature-based attention network (Abdulmaksoud &
 * Ahmed, ITEC 2025) run on the same inputs. Their mean is the SOC estimate; their spread
 * sets the width of the band: half-width = SOC_Q * (spread + SOC_EPS), where SOC_Q was
 * calibrated on held-out drive cycles (split conformal prediction).
 *
 * No dynamic memory, no libraries beyond <math.h>. State: two 500-sample ring buffers for
 * the moving averages of voltage and current. Call soc_step() once per second.
 * Do not build with -ffast-math: it removes the isfinite() check on the sensor readings.
 */
#include "soc_estimator.h"

#include <math.h>

#include "soc_weights.h"

static float v_buf[SOC_WINDOW], i_buf[SOC_WINDOW], v_sum, i_sum;
static int buf_n, buf_pos;
static float last[3]; /* last valid voltage, current, temperature */
static int have[3];

/* y = W x + b, W is rows x cols, row-major (PyTorch layout) */
static void linear(const float *W, const float *b, const float *x, float *y, int rows, int cols) {
    for (int r = 0; r < rows; r++) {
        float acc = b[r];
        for (int c = 0; c < cols; c++) acc += W[r * cols + c] * x[c];
        y[r] = acc;
    }
}

/* LinearResidualBlock with BatchNorm folded into w2/b2: out = w2*relu(w1*x+b1)+b2 + wm*x+bm */
static void block(const float *w1, const float *b1, const float *w2, const float *b2,
                  const float *wm, const float *bm, const float *x, int in, float *out) {
    float h[SOC_H], m[SOC_H];
    linear(w1, b1, x, h, SOC_H, in);
    for (int j = 0; j < SOC_H; j++) h[j] = h[j] > 0.0f ? h[j] : 0.0f;
    linear(w2, b2, h, out, SOC_H, SOC_H);
    linear(wm, bm, x, m, SOC_H, in);
    for (int j = 0; j < SOC_H; j++) out[j] += m[j];
}

/* residual feature-wise attention: x = x * softmax(W x + b) + x */
static void attention(const float *W, const float *b, float *x) {
    float a[SOC_H], mx = -1e30f, sum = 0.0f;
    linear(W, b, x, a, SOC_H, SOC_H);
    for (int j = 0; j < SOC_H; j++) mx = a[j] > mx ? a[j] : mx;
    for (int j = 0; j < SOC_H; j++) { a[j] = expf(a[j] - mx); sum += a[j]; }
    for (int j = 0; j < SOC_H; j++) x[j] = x[j] * (a[j] / sum) + x[j];
}

#define BLK(k, l) m##k##_blk##l##_w1, m##k##_blk##l##_b1, m##k##_blk##l##_w2, m##k##_blk##l##_b2, m##k##_blk##l##_wm, m##k##_blk##l##_bm
#define MEMBER(k)                                                                         \
    static float member##k(const float raw[SOC_IN]) {                                    \
        float x[SOC_IN], h[SOC_H], t[SOC_H];                                             \
        for (int j = 0; j < SOC_IN; j++) x[j] = (raw[j] - m##k##_lo[j]) / (m##k##_hi[j] - m##k##_lo[j]); \
        block(BLK(k, 0), x, SOC_IN, h);                                                  \
        attention(m##k##_att0_w, m##k##_att0_b, h); block(BLK(k, 1), h, SOC_H, t);       \
        attention(m##k##_att1_w, m##k##_att1_b, t); block(BLK(k, 2), t, SOC_H, h);       \
        attention(m##k##_att2_w, m##k##_att2_b, h); block(BLK(k, 3), h, SOC_H, t);       \
        attention(m##k##_att3_w, m##k##_att3_b, t); block(BLK(k, 4), t, SOC_H, h);       \
        attention(m##k##_att4_w, m##k##_att4_b, h); block(BLK(k, 5), h, SOC_H, t);       \
        float z = m##k##_out_b[0];                                                       \
        for (int j = 0; j < SOC_H; j++) z += m##k##_out_w[j] * t[j];                     \
        return 1.0f / (1.0f + expf(-z));                                                 \
    }
MEMBER(0)
MEMBER(1)
MEMBER(2)
MEMBER(3)
MEMBER(4)

void soc_reset(void) {
    v_sum = i_sum = 0.0f;
    buf_n = buf_pos = 0;
    have[0] = have[1] = have[2] = 0;
}

soc_band_t soc_estimate(const float in[SOC_IN]) {
    float p[SOC_K] = {member0(in), member1(in), member2(in), member3(in), member4(in)};
    float mean = 0.0f, var = 0.0f;
    for (int k = 0; k < SOC_K; k++) mean += p[k];
    mean /= SOC_K;
    for (int k = 0; k < SOC_K; k++) var += (p[k] - mean) * (p[k] - mean);
    float spread = sqrtf(var / (SOC_K - 1)); /* sample standard deviation */
    float half = SOC_Q * (spread + SOC_EPS);
    soc_band_t r = {mean, mean - half, mean + half, spread};
    if (r.lo < 0.0f) r.lo = 0.0f;
    if (r.hi > 1.0f) r.hi = 1.0f;
    return r;
}

/* Replace a NaN or infinite reading with the last valid one. A single NaN would otherwise
 * stay in the running sums until soc_reset(). Returns 0 if there is no valid reading yet. */
static int hold_last(int ch, float *x) {
    if (isfinite(*x)) { last[ch] = *x; have[ch] = 1; }
    else *x = last[ch];
    return have[ch];
}

soc_band_t soc_step(float voltage, float current, float temperature) {
    int ok = hold_last(0, &voltage);
    ok &= hold_last(1, &current);
    ok &= hold_last(2, &temperature);
    if (!ok) { soc_band_t unknown = {0.5f, 0.0f, 1.0f, 1.0f}; return unknown; }
    /* causal 500-sample (500 s) moving averages, as in the official preparation */
    if (buf_n == SOC_WINDOW) { v_sum -= v_buf[buf_pos]; i_sum -= i_buf[buf_pos]; } else buf_n++;
    v_buf[buf_pos] = voltage; i_buf[buf_pos] = current;
    v_sum += voltage; i_sum += current;
    buf_pos = (buf_pos + 1) % SOC_WINDOW;
    float in[SOC_IN] = {voltage, current, temperature, v_sum / buf_n, i_sum / buf_n};
    return soc_estimate(in);
}
