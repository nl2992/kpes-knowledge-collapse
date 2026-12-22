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

## E85 question-aware identification with a direct-answer control (protocol e85_protocol.md, frozen before scoring; 6,546 E31 challenger pairs, 20.3 points of headroom)
Judge Llama-3.1-8B-Instruct (4-bit), 13,092 new passes. Net gain over plurality in percent of the 8,900 items, override thresholds fitted on the other outer language folds (floor 0):
| arm | net gain | language-cluster 95% interval | override rate | AUROC for a positive gain |
|---|---|---|---|---|
| E31 stacker rule (reference) | +1.20 | [0.49, 1.96] | 26% | .65 |
| QC question plus the two candidates | +1.46 | [0.70, 2.21] | 26% | .64 |
| C candidates only | 0.00 (fitted threshold never overrides; fixed zero threshold −3.39) | | 0% | .51 |
| D direct answer restricted to the two candidates (E45 logits) | +3.08 | [1.96, 4.22] | 28% | .71 |
- QC minus stacker +0.26 [−0.58, 0.99] (language), QC minus D −1.62 [−2.39, −0.85], QC minus C +1.46 [0.70, 2.21], D minus stacker +1.88 [0.59, 2.95].
- Frozen criteria: success (QC at least 1 pp above the stacker with a positive interval over D) not met; the lenient reading (QC at least 0.5 pp above the stacker and level with D) not met (+0.26 and below D). Reading: the candidates-only control carries no signal, so the judge does use the question, but the question-aware pairwise comparison is no better than the stacker and clearly worse than letting the same model answer directly. The recoverable gain in this setting comes from a stronger model, not from identifying the correct minority answer with a better comparison. Llama-8B alone is not cost matched to the 3B members, so D is a stronger-model reference and not a deployable gain over the ensemble.

## E87 model-based answer equivalence on the 200 BLEnD free-form items (post hoc extension of E70A, no new bar frozen)
Llama-3.1-8B judged 1,521 pairs of distinct normalised answers to the same question (question text shown); clusters are connected components of "equivalent" pairs; correctness labels are the E65 human labels. Plurality accuracy over the five members: exact 37.0%, normalised 38.5%, LLM equivalence at logit margin 0: 36.0% (3.07 classes per item, so it merges wrong answers with correct ones), margin above 2: 38.5% (identical to normalisation). Suppressed questions 41, 38, 43 and 38. No model-based setting beats normalisation, and the loose setting loses accuracy, so a deployable judge from this model does not recover the human-grouped gap (E70A). Not a test of a stronger judge.

## E89 generative-aggregation pilot with measured cost (INCLUDE, 8,900 items, three members, post hoc, no bar frozen)
Llama-3.1-8B (4-bit) reads the question, the options and the three members' answer letters and answers once. Accuracy: plurality of the members 45.79%, generative aggregator 49.08%, Llama answering alone 49.55%. Aggregator minus plurality +3.29 points (item interval 2.26 to 4.33, language-cluster 2.14 to 4.40). Aggregator minus Llama alone −0.47 (language-cluster −1.60 to +0.69). Llama alone minus plurality +3.76 (1.82 to 5.44). Cost: 8,900 passes, 1.97 million prompt tokens, 1,537 s on one RTX 4060 laptop GPU (about 0.17 s per item), on top of the three members' passes. Reading: the generative aggregator beats plurality, but it does no better than the same model answering alone, so the gain comes from the stronger model and not from reading the members' answers.

## ARIS round 7 corrections (2026-12-21)
- E85 estimates are reported with the fixed zero override threshold, because thresholds fitted on the other outer folds reuse E31 first-stage predictions trained on the evaluation fold. Fixed-threshold net gains: QC +1.08 [0.01, 2.10], candidates-only -3.39, direct restricted +3.12 [1.79, 4.38], stacker +1.49 [0.69, 2.37]; QC minus stacker -0.42 [-1.45, 0.47], QC minus direct -2.04 [-2.78, -1.31], direct minus stacker +1.63 [0.44, 2.71]. The fitted-threshold figures given above are kept as descriptive only.
- E83 wording: the empirical redraw reproduces 57 to 64 percent of the observed-to-uniform gap; the frequencies include the selected members and use held-out labels. The screen applies to the sampled initial pool. Four HELM questions with several correct letters were not excluded.
- E84 LRB holdouts are benchmark-pool holdouts with shared-question exposure (1,434 shared questions). E86 certifies only the grouped_split 80/20 splits, not the 50/50 splits of E68 and E84.
- E87: strict margin gives the same accuracy as normalisation with 4.10 against 4.25 classes per item; grouping uses transitive closure and a fixed representative order; E87 is post hoc and has no protocol addendum.
- E82 flagship accuracy moves by up to 0.40 pp; newly covered contribution at k=8 is +0.06 pp.

## E88 independent human grouping on the 200 BLEnD items (scored 2026-12-21)
Annotator not an author, blind to correctness and model names, 863 answers. Plurality accuracy: exact 37.0, human groups 39.5, merge-all-correct oracle 44.0 (suppressed items 41, 36, 27). Human minus exact +2.5 points, paired item bootstrap 95% interval -0.5 to +6.0. Groups per item 3.98 (human) against 4.32 (exact). Inter-annotator agreement not measured (one annotator). Scorer `e88_score_grouping.py`, output `experiments/e88_grouping_results.json`.

## ARIS round 7 items completed (2026-12-21)
- E83 rerun excluding the four HELM questions where a response is scored correct with a letter other than the stored gold (none on CulturalBench). Suppression changes by at most 0.01 points: HELM k=3 observed 4.13, uniform 3.39, empirical 3.86; k=5 5.16, 3.86, 4.70; CulturalBench k=3 unchanged at 8.55, 6.26, 7.58. Share of the observed-to-uniform gap reproduced by the empirical redraw is now 58 to 65 percent. The unfiltered output is kept as `e83_collision_mechanism_unfiltered.json`.
- E86 audit scope: the questions-disjoint check covers the `grouped_split` 80/20 splits only. E68 and E84 use their own 50/50 splits, which were not audited.
- E84 `plugin_only` is a fitted linear predictor on retention measured on the separate half of the questions, so it is an upper-reference baseline and not a calibration-only rule.

## ARIS round 8 notes
- `retention_old` in `e82_coverage_transition.py` equals 1 for the uncovered cohorts, where retention is undefined. The HELM body paragraph uses only the covered and newly covered cohorts and is unaffected.
- The `m == w` tie diagnostic pools distinct correct strings, so it measures ties on multiple-choice letters and is not a general free-form tie rate.
- The small LRB cache holds 23 correct-labelled empty responses across 13 FinQA questions. Raw correctness coverage can exceed selectable-answer coverage by that amount on those questions. HELM is unaffected.
- E85 `ci_item` resamples only challenger-pair items while dividing by 8,900, so it is an interval conditional on pair availability. The paper reports the language-cluster bootstrap, which uses the full denominator.
- Item-level overlap between the MMLU-Pro P set and the MMLU-Pro questions inside the two LRB pools is not checked, so E90 is described as a newly evaluated model pool on MMLU-Pro and not as unseen items. E90 to E92 intervals describe scenario variation conditional on the fitted policies.
- 2026-12-22 fixes in `e82_coverage_transition.py`: `retention_old` and a new `retention_new` are computed over covered questions only and are undefined (null) for cohorts with no covered questions; the tie diagnostic now compares the largest correct bloc with the largest wrong bloc. Accuracy, coverage and suppression changes are identical to before (HELM k=3, 5, 8: -0.90, -2.03, -3.36 points).
