# E91 and E92 remedies for the negative results (frozen 2026-12-21, before either script was run)

Negative results being addressed. (i) E90: subject-competence weighted voting loses 0.70 points to plurality on the fresh MMLU-Pro set P, and the diagnosis rule never used its aggregation branch. (ii) E82, E83, E90: coverage selection lowers accuracy against accuracy top-k on every benchmark. All variants below are listed here in advance. No variant is tuned on test data. Missed criteria are reported as measured.

## E91 confidence-aware aggregation (altered approach to suppression)
Reason. Plurality discards member confidence, and the letter logits of every E90 member were stored. A member that is right with high confidence is outvoted by two members that guess different wrong answers or the same wrong answer with low confidence.
Data. E90 sets P (5,222), S (6,810) and all (12,032), 9 members. Scenarios as in E90 (k in {3, 5}, 15 split seeds, 10 initial pools, ensemble = accuracy top-k of the initial pool chosen on the calibration split).
Aggregators (all calibration-only fitting):
- plurality (E90 baseline, calibration-rank ties);
- group competence vote (E90 `agg` baseline);
- linear pool: average of member probabilities after per-member temperature scaling (temperature fitted on the calibration split by negative log-likelihood, grid 0.25 to 8);
- log pool: sum of member log-probabilities, same temperatures;
- calibrated-accuracy weighted log pool: log-pool with member weight equal to the calibration log-odds of accuracy clipped at zero.
Primary aggregator, fixed now: the linear pool. Others are secondary and reported in full.
Criteria. Primary: linear pool minus plurality above zero with a cluster-bootstrap interval excluding zero on both P and S, and no loss against the strongest single member chosen on calibration. Lenient: positive on one of P and S and not negative on the other.

## E92 accuracy-floored coverage selection (altered approach to selection omission)
Reason. E82 shows the loss comes from replacing accurate members, so the replacement is constrained rather than abandoned.
Selector. Restrict candidates to initial-pool models whose calibration accuracy is within delta of the best member, delta in {0.03, 0.06}, always including the best-calibrated member, then greedy coverage on calibration over the restricted set, k members, plurality voting with calibration-rank ties. Both deltas reported. Primary delta 0.03.
Data. HELM MMLU, LRB small, LRB flagship, CulturalBench (k = 3, 5 as in E69, split seeds 0 to 4, 10 to 14, 20 to 24, ten pools) plus MMLU-Pro P and S.
Criteria. Primary: floored coverage minus accuracy top-k at least -0.1 points (no loss) with the interval upper bound above zero in every benchmark, and positive with an interval excluding zero in at least two. Lenient: loss at most one third of the unconstrained coverage loss in every benchmark.
