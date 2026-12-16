# E63: three-way split of plurality error (2026-12-15)

error = pool absence (no pool model right) + selection omission (some pool model right, no selected one) + suppression (a selected model right, vote wrong).
Cached E2 selections and indicators, 0 model passes. Code `experiments/e63_three_way.py`; output `experiments/e63_three_way.json` (all k, shares, worst group, contrasts, 95% intervals); figure and table `paper/figures/fig7_threeway.py`.
Checks: terms sum to the error on every question and seed; suppression and (absence + omission) match the `dec_*` values in the e08 summaries to under 1e-15.

Top-k plurality, points of test questions:

| pool | k | pool absence | selection omission | suppression | error | largest share |
|---|---|---|---|---|---|---|
| helm_mmlu (79) | 3 | 0.6 | 6.5 | 4.8 | 11.9 | selection omission 55% |
| helm_mmlu (79) | 8 | 0.6 | 3.6 | 7.1 | 11.3 | suppression 63% |
| llmrouterbench (20) | 3 | 8.3 | 9.5 | 10.2 | 28.0 | suppression 37% |
| llmrouterbench (20) | 8 | 8.3 | 3.0 | 15.8 | 27.2 | suppression 58% |
| llmrouterbench_flagship (12) | 3 | 21.1 | 5.1 | 7.9 | 34.1 | pool absence 62% |
| llmrouterbench_flagship (12) | 8 | 21.1 | 1.2 | 14.3 | 36.6 | pool absence 58% |
| culturalbench (10) | 3 | 1.5 | 2.7 | 5.4 | 9.6 | suppression 56% |
| culturalbench (10) | 8 | 1.5 | 0.2 | 7.5 | 9.1 | suppression 82% |

Which stage loses most depends on the pool and on k. Pool absence depends on pool size and membership, so it is not comparable across benchmarks. The worst-group figures are minimum statistics with biased intervals.
