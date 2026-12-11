# E51 small-first cascade baseline (EXPLORATORY; cached E48/E49 scores, no model runs)
`experiments/e51_small_first.py` -> `e51_small_first.json`. Small-first cascades (the order used by the closest prior work) escalate to the full 4-model pool when the first stage is unsure. Escalation rate r is a fixed grid, not tuned. Cost = parameters touched per item (billions): anchor-first cascade (frozen) 13.3 (E48) / 12.2 (E49); SF-Qwen (Qwen2.5-3B first) 3+14.8r; SF-3small (three small models, prob-average, first) 9.8+8r. 95% cluster CIs of the difference to the anchor-first cascade.

| Method (cost B) | E48 acc | vs anchor-first cascade (E48) | E49 acc | vs anchor-first cascade (E49) |
|---|---|---|---|---|
| anchor-first cascade (13.3 / 12.2) | 49.76 | - | 56.75 | - |
| SF-Qwen r=0.5 (10.4) | 48.16 | -1.59 [-2.39, -0.73] | 56.46 | -0.28 [-1.40, +0.89] |
| SF-Qwen r=0.75 (14.1) | 49.49 | -0.26 [-0.84, +0.35] | 57.11 | +0.37 [-0.57, +1.24] |
| SF-3small r=0.5 (13.8) | 48.76 | -1.00 [-1.63, -0.37] | 56.89 | +0.14 [-0.77, +1.02] |
| full pool (17.8) | 49.67 | -0.08 [-0.52, +0.37] | 57.05 | +0.30 [-0.49, +1.08] |

## Reading
- At comparable cost (13.3-14.1 B), the small-first cascades are not better than the anchor-first cascade on either dataset: E48 they are lower or equal (SF-3small -1.00 [-1.63, -0.37] at 13.8 B), E49 they are equal within noise. The anchor-first order is **not shown to be superior in general**; it is clearly better on E48 at matched cost and indistinguishable on E49.
- Every method that spends the full 17.8 B converges to the full-pool accuracy; the cascades' advantage is cost, not a higher ceiling.
- Cost-accounting caveat: "parameters touched" ignores that the 8B model is 4-bit and that small members run cheaper per parameter; real latency and memory would differ and have not been measured.
- Scope: exploratory reanalysis on data already used for confirmation; the frozen primaries (P1) are unaffected.
