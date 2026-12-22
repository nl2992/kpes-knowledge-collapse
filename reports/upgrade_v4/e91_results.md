# E91 and E92 results (run 2026-12-21, protocol `e91_protocol.md`)

## E91 confidence-aware aggregation on the E90 sets (accuracy points, cluster bootstrap over (k, seed) cells)
Plurality 40.26 (P and S), linear pool 40.65 (P), 41.05 (S), 40.51 (all); group-competence vote 39.56 (P), 42.81 (S); strongest single member chosen on calibration 39.38 (P), 42.81 (S).
- Primary, linear pool minus plurality: P +0.39 [0.19, 0.56], S +0.79 [0.61, 0.98], all +0.74 [0.60, 0.88]. Positive with an interval above zero on both sets.
- Linear pool minus the strongest single member: P +1.27 [1.05, 1.47], S -1.76 [-2.16, -1.36]. The no-loss part of the primary criterion is met on P and missed on S, where Qwen2.5-7B alone reaches 44.9% and dominates the pool. The lenient criterion (positive on at least one set, not negative on the other) is met.
- Log pool: +0.05 [-0.18, 0.25] on P and +0.05 [-0.13, 0.23] on S, no difference from plurality on either set separately. Pooled over both sets the difference is +0.27 [0.13, 0.41].
- Frozen weighted log pool (log-odds of accuracy clipped at zero) collapsed to 10.8% and 11.9% accuracy. With ten options and accuracies near 0.3 every log-odds is negative, so every weight clips to zero. This is a defect of the frozen specification and is reported as measured. It is not used.
- Post hoc variants (not frozen): chance-corrected weights log(a (K-1) / (1-a)). Weighted linear pool minus plurality +0.48 [0.30, 0.65] on P and +1.61 [1.40, 1.82] on S; minus the strongest single member +1.36 on P and -0.94 [-1.29, -0.60] on S (all items -0.08 [-0.34, 0.17]). Weighted log pool +0.14 on P and +1.03 on S.
Reading. Member confidence recovers part of what plurality suppresses, where group-competence voting did not on P. A pool dominated by one strong member (S) is still best served by that member.

## E92 accuracy-floored coverage selection (floored or coverage minus accuracy top-k, points)
| Benchmark | Coverage | Floor 0.03 | Floor 0.06 |
|---|---|---|---|
| HELM MMLU | -1.27 [-1.45, -1.09] | +0.09 [0.05, 0.14] | -0.05 [-0.09, 0.01] |
| LRB small | -0.24 [-0.33, -0.16] | 0.00 | +0.02 [0.01, 0.04] |
| LRB flagship | +0.05 [-0.02, 0.12] | -0.01 [-0.03, 0.00] | -0.01 [-0.03, 0.01] |
| CulturalBench | -2.69 [-3.44, -1.93] | 0.00 | -0.02 [-0.05, 0.00] |
| MMLU-Pro P | -0.20 [-0.28, -0.12] | -0.01 [-0.03, 0.00] | -0.06 [-0.11, -0.01] |
| MMLU-Pro S | -0.27 [-0.37, -0.16] | 0.00 | 0.00 |
Primary criterion (no loss everywhere and a positive interval in at least two benchmarks) is missed: floor 0.03 is positive in one (HELM, +0.09). The lenient criterion (loss at most a third of the coverage loss in every benchmark) is met. The floor removes the coverage loss mostly by returning the accuracy top-k set, since few pool models sit within three points of the best, so it avoids the harm and adds almost nothing.

## E91b candidate-restricted pooling (ARIS round 8, cached logits)
Script `experiments/e91b_restricted_pooling.py`, output `e91b_restricted_pooling.json`. The linear pool takes an argmax over all ten letters, so it could pick a letter no selected member gave. Restricting the argmax to letters some selected member chose changes accuracy by at most 0.02 points (restricted minus plurality +0.39 [0.20, 0.57] on P, +0.77 [0.60, 0.95] on S, +0.74 [0.61, 0.87] on all items; unrestricted minus restricted +0.00 [-0.02, 0.03] on P). Rescues (pool right, no selected member right) are 0.21% of test questions on P and 0.19% on S, against recoveries of 4.01% and 4.65% (plurality wrong, pool right, some member right) and destructions of 3.83% and 4.05%. The E91 gain is therefore retention of member answers. The single-model comparator is the calibration-best member of each initial pool.

## E91c question-level bootstrap (2026-12-22)

`experiments/e91c_question_bootstrap.py` resamples questions (fitted temperatures, pools and splits held fixed). A question's value is its mean paired difference over the scenarios in which it was a test item, so the point estimates are question-weighted and differ from the scenario-weighted E91b values (+0.39, +0.77).

| Set | Questions | Restricted minus plurality (pp) | Unrestricted linear minus plurality (pp) | Unrestricted minus restricted (pp) |
|---|---|---|---|---|
| P | 5,045 | +0.52 [0.13, 0.90] | +0.53 [0.13, 0.93] | +0.02 [-0.04, 0.08] |
| S | 6,581 | +1.01 [0.66, 1.37] | +1.03 [0.65, 1.41] | +0.02 [-0.03, 0.07] |
| All | 11,634 | +0.68 [0.42, 0.94] | +0.69 [0.42, 0.96] | +0.00 [-0.04, 0.04] |

## E92b floor diagnostics (2026-12-22)

`experiments/e92b_floor_diagnostics.py` reports, on the E92 scenarios, mean test accuracy, oracle coverage, worst-group oracle coverage, retention (accuracy / coverage), models replaced relative to top-k and the share of scenarios whose set differs from top-k (`e92b_floor_diagnostics.json`). The 0.03 floor differs from top-k in 26% (HELM), 0% (LRB small, CulturalBench), 1.3% (LRB flagship), 0.7% (MMLU-Pro P) and 0% (MMLU-Pro S) of scenarios. HELM worst-group coverage is 61.96% (top-k), 62.00% (floor 0.03) and 68.07% (plain coverage); retention is 93.4%, 93.4% and 91.2%.
