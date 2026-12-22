# E90 results (new-pool MMLU-Pro check, run 2026-12-21, protocol `e90_protocol.md`)

Data. MMLU-Pro test, 9 scored models (pool reduced from 12, see the protocol deviations), letter-logit answers. Primary set P = 5,222 items not derived from MMLU. Secondary set S = 6,810 MMLU-derived items. 300 scenarios per set (k in {3, 5}, 15 split seeds, 10 initial pools). Intervals are cluster bootstraps over the 30 (k, seed) cells.

## Primary set P (accuracy in points, mean over scenarios)
Status quo 40.26, strongest single model 39.38, diagnosis rule v2 40.98, calibration-accuracy selection 40.89, always-expand 40.98, coverage selection 40.06, weighted aggregation 39.56, joint 39.58.
- H1. v2 minus calibration-accuracy selection +0.09 [-0.00, 0.18], so non-inferior at the 0.5 margin. v2 minus status quo +0.72 [0.55, 0.88]. The strict criterion (at least 1.5 points) is missed, the lenient one (non-inferior and positive) is met. Caveat: the pool-absence share was at least 0.50 in all 300 P scenarios, so v2 always chose expand and equals always-expand here. The agg branch of the rule was never exercised on P.
- H2. Coverage selection minus accuracy top-k -0.20 [-0.29, -0.13] (k = 3 -0.24, k = 5 -0.17). Met, with a tolerance of 0.5 points (coverage selection may be up to 0.5 points better and still meet it). Coverage selection was not better than top-k beyond that tolerance in 94% of cells.
- H5. Weighted aggregation minus plurality -0.70 [-0.88, -0.53]. Not met. Aggregation lowers accuracy on P.
- H3. Stage rates as shares of all questions, k = 3 / 5 / 8: pool absence 29.5% (all k), selection omission 15.4 / 8.7 / 1.0, suppression 15.6 / 21.2 / 29.2. Suppression grows with k and overtakes selection omission by k = 5, as in the earlier benchmarks.

## Secondary set S
Status quo 40.26, v2 43.76, calibration-accuracy 44.45, always-expand 42.52, always-agg 42.81.
- H1. v2 minus calibration-accuracy -0.69 [-0.93, -0.46], so non-inferiority is not met (lower bound below -0.5). v2 minus status quo +3.50 [3.17, 3.80]. v2 chose expand in 173 scenarios and weighted aggregation in 127.
- H2. -0.27 [-0.37, -0.16]. H5 +2.55 [2.15, 2.94]. Stage rates, k = 3 / 5 / 8: pool absence 25.6%, omission 14.7 / 8.0 / 1.9, suppression 16.0 / 24.8 / 33.1.
Pooled set (12,032 items): v2 minus calibration-accuracy -0.85 [-1.03, -0.67], v2 minus status quo +1.77 [1.51, 2.04], coverage -0.04 [-0.14, 0.05], aggregation +1.29 [1.06, 1.53].

## Scope and open items
- H4 (regime model fitted on the four earlier benchmarks, no refit) was not run. The regime machinery needs benchmark-specific family and dependence features that were not rebuilt for this pool.
- Pool of 9, one 4-bit model, zero-shot letter logits with a 1,536-token cut. Accuracies are low (single models 19 to 43%), so the regime has weak members and ten options.
- The 30 clusters share items across scenarios. The intervals describe scenario variation in this pool and are not intervals over a population of benchmarks.
- A single new-pool benchmark. The result is one prospective check, not a general confirmation.

## Overlap with the LRB pools (E90b, 2026-12-22)

Question text was matched (first 80 normalised characters) between the TIGER-Lab MMLU-Pro test set and the MMLU-Pro records of the LRB small (1,001 items) and flagship (3,000 items) pools. Union overlap with E90: 1,390 of 5,222 P items (26.6%) and 1,966 of 6,810 S items (28.9%). The models are new, the questions partly are not. `experiments/e90b_nonoverlap.py` reruns the E90 analysis on the non-overlapping items (`experiments/e90b_nonoverlap.json`):

| Set | Items | v2 minus status quo (pp) | v2 minus calibration-accuracy selection (pp) | Choices expand / agg |
|---|---|---|---|---|
| P, all | 5,222 | +0.72 [0.55, 0.88] | +0.09 [-0.00, 0.18] | 300 / 0 |
| P, no LRB overlap | 3,832 | +0.53 [0.33, 0.74] | +0.05 [-0.03, 0.14] | 300 / 0 |
| S, all | 6,810 | +3.50 [3.17, 3.80] | -0.69 [-0.93, -0.46] | 173 / 127 |
| S, no LRB overlap | 4,844 | +4.19 [3.83, 4.55] | -0.85 [-1.08, -0.60] | 165 / 135 |

The conclusions are unchanged on the non-overlapping items.
