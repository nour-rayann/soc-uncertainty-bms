/* Check the C estimator against PyTorch on one US06 drive per temperature.
 * Build: cc -O2 -std=c99 host_test.c soc_estimator.c -lm -o host_test && ./host_test reference_us06.csv
 * soc_reset() is called at the start of each drive. Then it checks that bad readings (NaN, infinity)
 * don't spread to later outputs. */
#include <math.h>
#include <stdio.h>

#include "soc_estimator.h"

/* Bad readings must not break later outputs. Returns the number of failed checks. */
static int bad_reading_test(void) {
    int fails = 0;
    soc_reset();
    soc_band_t r = soc_step(NAN, -1.0f, 25.0f); /* nothing valid yet: must say "unknown" */
    fails += !(r.lo == 0.0f && r.hi == 1.0f);
    for (int k = 0; k < 1500; k++) {
        float v = k == 100 ? NAN : 3.8f, i = k == 200 ? INFINITY : -1.0f, t = k == 300 ? NAN : 25.0f;
        r = soc_step(v, i, t);
        fails += !(isfinite(r.soc) && isfinite(r.lo) && isfinite(r.hi) && isfinite(r.spread));
    }
    soc_band_t bad = r;
    soc_reset();
    for (int k = 0; k < 1500; k++) r = soc_step(3.8f, -1.0f, 25.0f);
    fails += fabsf(bad.soc - r.soc) > 1e-5f; /* same answer as with no bad readings */
    return fails;
}

int main(int argc, char **argv) {
    FILE *f = fopen(argc > 1 ? argv[1] : "reference_us06.csv", "r");
    if (!f) { perror("reference file"); return 1; }
    char line[256];
    if (!fgets(line, sizeof line, f)) return 1; /* header */
    double max_mean = 0, max_std = 0;
    long n = 0, drives = 0;
    int drive, prev = -1;
    float v, i, t, mean, std;
    while (fscanf(f, "%d,%f,%f,%f,%f,%f", &drive, &v, &i, &t, &mean, &std) == 6) {
        if (drive != prev) { soc_reset(); drives++; prev = drive; }
        soc_band_t r = soc_step(v, i, t);
        double dm = fabs(r.soc - mean), ds = fabs(r.spread - std);
        if (dm > max_mean) max_mean = dm;
        if (ds > max_std) max_std = ds;
        n++;
    }
    printf("samples %ld, drives %ld, max |C - PyTorch| SOC mean %.2e, spread %.2e\n", n, drives, max_mean, max_std);
    int fails = bad_reading_test();
    printf("bad readings (NaN, infinity): %s\n", fails ? "FAILED" : "ok");
    if (fails) return 3;
    return max_mean < 1e-3 && max_std < 1e-3 ? 0 : 2; /* 0.1 % SOC: float32 vs float64 rounding */
}
