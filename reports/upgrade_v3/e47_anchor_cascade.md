# E47 — ensembles around a strong anchor (DEVELOPMENT; CPU; experiments/e47_anchor.py -> e47_anchor.json)

Direction set by the user on 2026-12-10. Anchor = Llama-3.1-8B (4-bit; ~8.0B params); small members = Qwen2.5-3B, Phi-4-mini, SmolLM3 (~9.8B total). 8,900 INCLUDE items, E36/E44/E45 leave-languages-out folds, micro accuracy, paired cluster bootstrap (356 clusters). Everything (temperatures, anchor weight, confidence thresholds) fit on training folds only. Cost = parameters touched per item relative to the full 4-member ensemble (17.8B = 1.0).

Methods: anchor alone; full 4-member calibrated log-linear pool (anchor weight chosen by train-fold NLL from {1,1.5,2,3,4,6}); **cascade**: use the anchor's answer unless its calibrated max-probability is below a train-fold quantile threshold, in which case query the three small members and pool all four; random cascade at the same query rate (control).

| Method | Query rate of small members | Cost vs full | Accuracy % |
|---|---|---|---|
| anchor alone | 0 | 0.45 | 49.55 |
| cascade, query least-confident 10% | 10.8% | 0.51 | 50.05 |
| cascade 20% | 20.4% | 0.56 | 50.36 |
| cascade 30% | 30.5% | 0.62 | 50.48 |
| cascade 50% | 50.3% | 0.73 | 50.94 |
| cascade 70% | 69.6% | 0.83 | 51.30 |
| cascade, train-optimal threshold | 66.7% | 0.82 | 51.18 |
| full 4-member pool | 100% | 1.00 | 51.07 |

Anchor weight chosen: 1 (equal) in all five folds, so the log-linear pool equals the equal-weight calibrated average (contrast 0.00).

| Contrast (pp) | Estimate | 95% CI |
|---|---|---|
| full pool - anchor alone | +1.52 | [+0.48, +2.59] |
| cascade 50% - anchor alone | +1.39 | [+0.57, +2.27] |
| cascade 30% - anchor alone | +0.93 | [+0.26, +1.62] |
| cascade 50% - random cascade, same rate | +0.87 | [+0.19, +1.52] |
| cascade 30% - random cascade, same rate | +0.65 | [+0.10, +1.22] |
| cascade 70% - random cascade, same rate | +0.80 | [+0.29, +1.32] |
| train-optimal cascade - full pool | +0.11 | [-0.28, +0.48] |

Reading (development only; threshold grid and method family were explored on these items, so the estimates are optimistic until confirmed): a confidence-gated cascade around the strong anchor recovers about 90% of the full ensemble's gain over the anchor while querying the small members on half the items (cost 0.73 of the full ensemble), and the gating beats random gating at the same query rate by +0.6 to +0.9 pp. The absolute gain over the anchor alone is modest (+1.0 to +1.8 pp) and costs 1.1-1.9x the anchor's compute. Not tested yet: stronger-single-model-at-equal-cost beyond the anchor (no larger local model), self-consistency of the anchor at the same cost, the effect of anchor-weight selection when the anchor is much stronger than members, and any confirmation.
Next: freeze the candidate (anchor + equal-weight pool; cascade threshold = train quantile for a stated query budget), estimate the paired SD for the confirmation contrasts, pick an untouched benchmark (Global-MMLU-Lite is in the HF cache and not referenced by any experiment script), and score the four models there.
