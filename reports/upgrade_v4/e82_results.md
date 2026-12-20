# E82 to E84 results (cached outputs, protocol e82_protocol.md)

Scripts `experiments/e82_coverage_transition.py`, `e83_collision_mechanism.py`, `e84_mechanistic_regime.py`; outputs `e82_coverage_transition.json`, `e83_collision_mechanism.json`, `e84_mechanistic_regime.json`.

## E82 coverage-transition cohorts (split seeds 0 to 4, calibration-only rankings, plurality, top-k accuracy against greedy coverage)
delta A = delta C - delta L holds exactly. HELM MMLU, percentage points of questions:
| k | delta A | delta C | delta L |
|---|---|---|---|
| 3 | -0.90 | +1.05 | +1.94 |
| 5 | -2.03 | +1.80 | +3.83 |
| 8 | -3.36 | +2.02 | +5.38 |
Cohort contributions to delta A on HELM (k = 3, 5, 8): newly covered +0.07, +0.07, +0.06; coverage lost -0.06, -0.04, -0.01; persistently covered -0.91, -2.06, -3.42; persistently uncovered 0.
- Questions that coverage selection newly covers (1.9% to 2.8% of questions) are answered correctly in only 3% to 4% of cases (mean correct supporters 1.0 to 1.6 against a largest wrong bloc of 1.7 to 4.8 before the change). The added coverage is almost entirely fragile singleton answers that plurality outvotes.
- The accuracy loss sits on the 92% to 95% of questions that were already covered. There the mean number of correct supporters falls (2.82 to 2.29 at k=3, 7.18 to 5.42 at k=8) and the largest wrong bloc grows (0.17 to 0.66, 0.72 to 1.77), so accuracy drops from .96 to .95 (k=3) and .93 to .89 (k=8).
- Frozen criterion (at least 60% of delta L from newly covered plus coverage lost) not met: net of coverage lost, newly covered plus lost account for 53%, 46% and 37% of delta L, and the share falls with k. The finding is instead that most of the loss is a weakened consensus on questions already covered.
- Other benchmarks. LRB small: delta A -0.57 (k=5) with the same pattern (persistently covered -0.52, newly covered +0.03). LRB flagship: delta A within 0.4 pp of zero at all k. CulturalBench k=3: delta A -6.04 with delta C -0.33, so there coverage selection loses by choosing weaker members and does not raise coverage at all (persistently covered -6.37).

## E83 repaired collision mechanism (HELM MMLU k=3, 5 and CulturalBench k=3, test seeds 20 to 24, native four-option questions with every member parsed)
Suppression in percent of questions:
| cell | observed | uniform wrong options (exact) | empirical distractor redraw | within-question permutation | random tie-break |
|---|---|---|---|---|---|
| HELM k=3 | 4.12 | 3.39 | 3.86 | 4.12 | 4.18 |
| HELM k=5 | 5.15 | 3.86 | 4.69 | 5.16 | 5.20 |
| CulturalBench k=3 | 8.55 | 6.26 | 7.57 | 8.55 | 10.05 |
- The exact enumeration reproduces the earlier Monte Carlo redraw (0.73, 1.29 and 2.29 pp against 0.73, 1.29 and 2.25).
- Redrawing wrong answers from each question's pool-wide wrong-answer frequencies recovers 64%, 64% and 57% of the gap between observed and uniform suppression. Most of the wrong-answer concentration is therefore attributable to attractive distractors that many models share, and about a third remains beyond question-level distractor popularity.
- Criterion (empirical within 1 pp of observed, uniform at least 1 pp lower) holds in two of three cells (HELM k=5 and CulturalBench; the HELM k=3 gap is 0.73). The ordering holds in all three.
- Tie-breaking by calibration rank helps: random tie-breaking raises suppression by 1.5 pp on CulturalBench (8.55 to 10.05) and by under 0.1 pp on HELM.
- The counterfactuals are diagnostics, not causal effects of changing models.

## E84 mechanistic regime model (33,035 E68 ensembles, leave one benchmark out, MAE of retention)
| holdout | strongest E77 baseline | mechanistic (singleton frequency, support, collision, gap, capability, k) | plug-in retention measured on the feature half |
|---|---|---|---|
| HELM | .0232 | .0146 (37% lower) | .0054 |
| LRB small | .0276 | .0340 (23% higher) | .0072 |
| LRB flagship | .0223 | .0575 (158% higher) | .0068 |
| CulturalBench | .0395 | .0508 (29% higher) | .0200 |
- Criterion (at least 10% lower MAE than the strongest baseline in three of four holdouts) not met (one of four). The lenient bar (5% in two) is not met either.
- Retention measured directly on a separate half of the questions predicts held-out retention far better than any feature model (MAE .005 to .020). Retention is better measured on calibration questions than predicted from ensemble statistics.
