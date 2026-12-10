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

## E45 — stronger single model and a 4th member (full population, dev; experiments/e45_llama_all.py, e45_analysis.py -> e45_analysis.json)
Llama-3.1-8B-Instruct (4-bit) scored as an ordinary member on all 8,900 INCLUDE items (same E24 prompt and contextual-token check; ~7,000+ of the items at batch 8, the last ~500 under token-budget batching after two GPU-memory stalls, disclosed in master_progress.md). Same E36/E44 leave-languages-out folds, micro accuracy, paired cluster bootstrap (356 clusters).
Compute note: Llama-8B (one pass, ~8B params) is roughly cost-comparable to the three small members together (~9.8B params); treat "Llama alone" as the stronger single model at about equal cost.

| Method | Accuracy % |
|---|---|
| 3-member plurality | 46.22 |
| 3-member calibrated prob. average | 47.47 |
| 3-member KPES-R (R3p) | 47.72 |
| **Llama-8B alone** | **49.55** |
| 3 members + Llama, plurality | 49.54 |
| 3 members + Llama, prob. average | 50.94 |
| 3 members + Llama, KPES-R | 51.09 |

| Contrast (pp) | Estimate | 95% CI |
|---|---|---|
| Llama alone - 3-member plurality | +3.33 | [+1.90, +4.68] |
| **Llama alone - 3-member KPES-R** | **+1.83** | **[+0.35, +3.31]** |
| Llama alone - 3-member prob. average | +2.08 | [+0.62, +3.55] |
| 4-member prob. average - Llama alone | +1.39 | [+0.27, +2.50] |
| 4-member prob. average - 3-member prob. average | +3.47 | [+2.77, +4.21] |
| 4-member KPES-R - 4-member prob. average | +0.15 | [-0.55, +0.84] |
| 4-member KPES-R - Llama alone | +1.54 | [+0.76, +2.36] |

Findings (development data): (1) **a single stronger model at about equal cost beats the whole 3-member ensemble, including KPES-R, by +1.8 pp [+0.4, +3.3]**, which fails the brief's requirement that KPES beat the strongest cost-matched baseline; (2) adding the stronger model as a member helps the ensemble (+3.5 pp over the 3-member average), so ensembles still add value around a strong member (+1.4 over Llama alone, but at ~2x the compute); (3) KPES-R's recovery/destruction gating adds nothing over a calibrated probability average even in the 4-member ensemble (+0.15 [-0.55, +0.84]).
