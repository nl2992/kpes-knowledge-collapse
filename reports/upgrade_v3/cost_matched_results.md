# Cost-matched comparison (WP6.2) — PARTIAL, development data (E44; experiments/e44_cost_matched.py -> e44_cost_matched.json)

Setting: INCLUDE E24+E29+E30, 8,900 items, 30 languages, fixed 3-model ensemble (3 member passes per item), 5-fold leave-languages-out (E36 folds), micro accuracy, paired cluster bootstrap over 356 item clusters (2,000 draws), 95% CI. All methods use the same cached passes, so equal cost; "best single member" uses one of the three (cheaper, chosen on training folds).

| Method | Accuracy % |
|---|---|
| Plurality | 46.22 |
| Best single member (train-fold choice) | 45.64 |
| Calibrated probability average | 47.47 |
| KPES-R (R3p) | 47.72 |

| Contrast (pp) | Estimate | 95% CI |
|---|---|---|
| R3p - plurality | +1.49 | [+0.70, +2.31] |
| **R3p - calibrated prob. average (strongest same-cost baseline)** | **+0.25** | **[-0.20, +0.70]** |
| R3p - best single | +2.08 | [+1.22, +2.95] |
| prob. average - plurality | +1.25 | [+0.55, +1.96] |
| prob. average - best single | +1.83 | [+1.09, +2.66] |
| plurality - best single | +0.58 | [-0.20, +1.35] |

Reading: the +1.49 pp R3p gain over plurality reproduces exactly. But against the strongest same-cost baseline, a calibrated probability average, KPES-R adds only +0.25 pp, indistinguishable from zero; the pre-set minimum for the cost-matched contrast (+1 pp) is not met, and on the definition in the brief most of the "recovery" gain is obtainable without any recovery/destruction machinery. Use this when positioning the paper: probability-aware aggregation, not minority-specific gating, accounts for roughly 84% of the plurality gain on this development set.

Caveats: development data (all items inspected earlier); fold assignment by language; no stronger-single-model-at-equal-cost, self-consistency, direct LLM judge, extra-model-call, unconditional/random verification or published-method baselines yet (E39 verifiers carried no information, so verification baselines would be uninformative here); the DFPE comparator is an abstract-level stand-in (E36), not a reproduction.
