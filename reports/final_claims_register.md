# Final claims register (2026-12-04)
Each row gives the claim, status, evidence file and scope limit. The statuses are supported / narrow / not supported / descriptive. Numbers are from the committed JSON.

| # | Claim | Status | Evidence | Scope limit |
|---|---|---|---|---|
| C1 | Suppression is 63%, 58% and 39% of top-k plurality error at k=8 (HELM, LRB small, LRB flagship without SimpleQA); 82% on CulturalBench | supported | `e08_summary_*.json`, `e13_*.json` | cached outputs; SimpleQA excluded because its records hold grader letters |
| C2 | Greedy coverage selection raises worst-subject oracle coverage on MMLU but lowers voted accuracy | supported | `e02/e04` summaries | MMLU pools; does not replicate on LRB or CulturalBench |
| C3 | On top-k ensembles at k=8 the best non-plurality aggregators recover 38% (small) / 36% (flagship) of suppressed answers, gross (net suppression reduction at most 12% / 23%); 41% was a pairwise-diverse ensemble (corrected 2026-12-16); beat best single model by 4.0 points in the small LRB pool, no detectable gain in the flagship pool | supported / null | `e08_summary_*` | flagship null is "no detectable gain", not equivalence |
| C4 | At matched cost, ensembles of cheaper models beat the best affordable single model by 0.8 and 3.9 points at 0.1x and 0.5x gpt-5 cost; trail gpt-5 by 7.0 points at 1x; +0.1 at 1.1x and above | supported | `e09_cost_paired.json` | flagship pool, 5 splits |
| C5 | BLEnD preregistered reversal rule not met; accuracy equivalent within +-2 points under the frozen scoring convention | supported | `reports/blend_results.md` | 5 small models, k=3; capability spread not ruled out |
| C6 | Among reliable singletons, plurality is wrong on .622 [.513, .726] of presentations under the preregistered scoring; no held-out analysis (E62) establishes majority plurality failure proper | fragile | `e14_analysis.json`, `reports/e14_results.md` | passes by 1.3 points under frozen scoring; under check-passing rescoring (E14-S) the top-k lower bound is .489 (not supported), greedy passes; singleton membership overlaps only 18 of 26 |
| C7 | Greedy-acquired items rarely have a reliable member (.115 vs .788) | descriptive | same | 26 acquired items |
| C8 | US/UK preference in the suppression tie-break | not supported | same (D=+.010 [-.010, +.029]) | interval spans zero |
| C9 | Suppression also occurs in narrower capability bands, and the share is larger in the imbalanced full pool (observational comparison; the contribution of imbalance is not isolated) | supported | `e09_capability_ci.json` | CulturalBench pools, different inference protocols |
| C10 | Joint failure sits between pairwise max-entropy and 1-factor IRT predictions | supported | e1 outputs | MMLU |

The claims concern descriptive measurements of answer availability, selection and retention in the evaluated model pools.
Protocol deviations are recorded in `reports/protocol_deviations.md` (D1 token check waived; E14 uses 5 models against the 8 planned).

## v4 additions (2026-12-20, post hoc on cached outputs unless stated)
- Decision-relevant AUROC. Stacker AUROC is .649 (.632 to .666) on 4,327 single-correct pairs and .555 (.523 to .586) on the 1,249 pairs it overrides (e31b_decision_auroc.json). Paper section 7.
- Regime map. Imbalance effect on retention is positive within accuracy bins, regime model beats accuracy-only in 3 of 4 leave-one-benchmark-out tests and 10 of 10 leave-one-family-out tests on HELM (e68_results.md). The protocol criterion S1 (retention lower with imbalance by at least .03) was not met. Paper appendix K.
- Diagnosis-guided intervention. +1.6 pp over the status quo, no gain over calibration-accuracy selection or always-expand, criteria E69-a to c not met (e69_results.md). Appendix K.
- Semantic re-aggregation. Automatic clusters recover 14 percent of the exact-to-oracle gap, suppression stays 24 to 32 percent of error (e70a_results.md). Appendix K.
- Information sets. No incremental gain beyond the stacker probabilities, best +0.10 pp [-0.33, +0.53] (e72_results.md). Section 7, Appendix K.
- Nested ladder (E76). With E31 inner and outer folds no information set beats the stacker (differences -0.35 to -0.02 pp, intervals include 0), headroom captured 5 to 7% (e74_results.md). Appendix K.
- Action choice (E74). Diagnosis rule +1.61 pp over status quo, -0.52 pp [-0.68, -0.38] against calibration-accuracy selection, about 49% fewer calibration outputs. Stage shares add no value over capability features for choosing an action. Only suppression to weighted voting replicates (4 of 6 cells). Discussion, Appendix K.
- Calibration size (E75, E75b). About 500 labels give median stage-rate errors of 0.3 to 1.4 pp. Dominant-stage identification (82 to 100% at a 3 pp gap) is matched by a benchmark-level default, so only the rates, not the dominant stage, are informed by the labels. Appendix K.
- Incremental value without base_cal_acc, question-disjoint LRB training and partition-local shuffles (E78). Stage shares give no reliable incremental gain (e74_results.md addendum). Appendix K.
- E73 amendment note (e73_amendment_note.md). The frozen plan is unsuitable for confirming the single-threshold rule.
- Regime baselines (E77). The E68 regime model is within 1% of the best baseline on HELM and LRB flagship and 17 to 42% worse on LRB small and CulturalBench. Appendix K.
- Not run. E70B (needs two new annotators and fresh outputs), E71 (generative aggregation needs new human labels for generated answers), E73 (fresh data of 7,000 or more items, plan frozen in e73_frozen_plan.md).
- Dependence-aware uncertainty (E79). Question and group bootstraps keep every sign and the interval classification of the four pooled E74 comparisons (the frontier-pool deficit becomes inconclusive); group intervals are 1.6 to 5 times wider and still condition on fitted policies. Language-cluster bootstrap leaves the E76 null unchanged. Appendix K.
- Collision sensitivity (E80, corrected to HELM and CulturalBench). Independent uniform wrong-answer redraws lower suppression by 0.7 to 2.2 pp (18 to 26% of it); this is a sensitivity bound on the collision share; main criterion not met, lenient met. Appendix K.
- Challenger headroom (E81). Choosing one challenger excludes 16.0% [13.4, 18.7] of the recovery opportunities an all-member oracle would have (24.2 against 20.3 points), between the 10% and 25% marks; descriptive. Appendix K.
- Coverage transitions (E82). On HELM greedy coverage changes accuracy by -0.90, -2.03 and -3.36 pp at k = 3, 5, 8, almost entirely on persistently covered questions; only 2.5 to 3.7% of newly covered questions are answered correctly. Appendix K (e82_results.md).
- Collisions and mechanistic regime model (E83, E84). Uniform-wrong-option enumeration gives 3.39 against 4.13 observed suppression on HELM at k = 3; the empirical redraw reproduces 58 to 65% of the gap. The mechanistic model is 37% better than the best baseline on HELM and worse on the other three holdouts. Appendix K.
- Question-aware judge (E85, fixed zero threshold). +1.08 pp [0.01, 2.10] over plurality, below a direct-answer control at +3.12 pp; the gain is associated with the stronger model. Appendix K.
- Model-based equivalence and independent grouping (E87, E88). On 200 BLEnD items plurality is 37.0% exact, 38.5% normalised, 39.5% independent human groups, 44.0% for the merge-all-correct oracle; human minus exact +2.5 pp [-0.5, 6.0]. Appendix K.
- Generative aggregation (E89). 49.08% against 45.79% plurality, 0.47 pp below the aggregator model answering alone. Appendix K.
- Fresh benchmark (E90, MMLU-Pro, 9 models, e90_results.md). On 5,222 non-MMLU-derived items the diagnosis rule is non-inferior to calibration-accuracy selection (+0.09 pp [-0.00, 0.18]) and +0.72 pp over the status quo (1.5 pp target missed); it chose expand in all scenarios; coverage selection -0.20 pp, weighted voting -0.70 pp. H4 not run. Appendix K.
- Superseded line above for E73. The E90 run is a new-pool check on MMLU-Pro of the E73 hypothesis with a smaller sample and a nine-model pool, not the registered E73 design.
- Remedies (E91, E92, e91_results.md). Linear pool of calibrated member probabilities +0.39 pp [0.19, 0.56] (P) and +0.79 pp [0.61, 0.98] (S) over plurality, -1.76 pp against the strongest member on S; floored coverage selection removes the coverage loss (differences -0.01 to +0.09 pp) mostly by returning top-k. Chosen after E90 results were known. Appendix K.
