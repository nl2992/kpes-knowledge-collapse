# BLEnD preregistered confirmation: results summary

Protocol: `reports/blend_preregistration.md` (design plus dated addenda). Analysis: `experiments/e12_blend_analysis.py`. Outputs: `experiments/e12_blend_analysis_test_{primary,alt}.json`. Logit hashes: `experiments/blend/test_logit_hashes.txt`, `test_alt_logit_hashes.txt` (raw logits are git-ignored).

## Setup
16 countries, 3,489 primary test items (3,318 with an alternative option set), split by template. Five models from three families (Qwen2.5-1.5B/3B, Qwen3-1.7B, Phi-4-mini, SmolLM3-3B), calibration accuracy .523 to .595. Primary contrast: greedy coverage vs top-k accuracy at k = 3, macro over countries, template-cluster bootstrap.

## Primary result (greedy minus top-k, percentage points, 95% CI)
| Statistic | Coverage | Plurality accuracy |
|---|---|---|
| Macro | +1.7 [0.5, 2.8] | +0.0 [-1.1, 1.1] |
| Worst country | +2.9 [-1.0, 7.8] | +0.6 [-3.8, 5.1] |
| Lower quartile | +3.0 [0.8, 5.2] | +0.2 [-2.2, 2.7] |
| Common weakest four | +3.3 [1.1, 5.7] | -1.2 [-3.5, 1.2] |

Preregistered success rule (coverage >= +3 with lower bound > 0, and accuracy <= -1 with upper bound < 0): **not met**. The accuracy interval lies inside the +-2 point equivalence band, so there is no detectable voting cost.

## Alternative option set (3,318 items)
Coverage +1.3 [0.3, 2.4]; plurality accuracy +0.6 [-0.6, 1.7]; equivalence holds (sensitivity analysis; no primary success label is assigned). Unchanged-gold-text subset reported in the JSON (`variant_sensitivity`).

## Other findings
For the top-k ensemble at k = 3: suppression is 15.9% of items (about 43% of top-k plurality error). Plurality beats the best single model by 2.8 points. The calibration-selected aggregator was plurality, so aggregation added nothing beyond plurality (a non-selected competence aggregator scored +0.2 points higher, without a paired test). Among suppressed items a US- or UK-tagged option won 24.4% of the time against 18.4% expected (exploratory; options alphabetical). Superseded as a test of US/UK preference by the rotation-controlled E15 contrast (`reports/e14_results.md`: D = +0.010 [-0.010, +0.029], not supported).

## Limits
Five small, Qwen-heavy models; matched-capability pool equals the full pool; the one-model-per-family comparison is degenerate (both selectors take all three models); k = 2 and 4 select identical models; BLEnD has been public since 2024 (contamination possible); options are alphabetical. The preregistered criterion is not met in this pool and accuracy is equivalent within +-2 points. Whether capability spread explains the contrast with MMLU is unresolved. Lower-quartile and common-set rows are secondary and cannot rescue the primary rule; template holdout permits overlapping topics.
