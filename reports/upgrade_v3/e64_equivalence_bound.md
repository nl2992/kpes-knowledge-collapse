# E64: bound on the effect of exact-string voting (2026-12-16, post hoc)

Code `experiments/e64_equivalence_bound.py`; output `experiments/e64_equivalence_bound.json` (all k). Cached data only; no code executed.

Oracle merge: the correct answers of the selected members become one candidate, wrong answers stay separate. A truth-preserving equivalence judge cannot do better for the correct side, so the merged suppression is a lower bound under any such judge. Exact-vote results reproduce the E2 indicators on every seed.

Top-8, suppression as percent of the questions in each subset (95% intervals in the JSON):

| pool | subset | exact | merged | share of error exact / merged |
|---|---|---|---|---|
| small | all | 15.8 | 12.3 | 58 / 52 |
| small | code | 32.8 | 16.8 | 68 / 52 |
| small | non-code | 12.6 | 11.5 | 55 / 52 |
| frontier | all | 14.3 | 12.2 | 39 / 35 |
| frontier | code | 6.2 | 2.1 | 44 / 21 |
| frontier | non-code | 15.8 | 13.9 | 39 / 36 |

Reading: exact-string voting matters mostly for code. The true effect of a real equivalence judge is smaller than this bound, by an unknown amount. Multiple-choice pools are unaffected.
