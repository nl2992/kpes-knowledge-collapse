# E1b–E5 results: HELM MMLU and LLMRouterBench (2026-11-28)

These are the runs R1–R5 from the run sheet. Every number below comes from these tracked summaries: `experiments/e01b_r1_summary.json`, `e02_summary*.json`, `e04_summary*.json` and `e05_summary*.json`. Raw rows and per-question indicators are under `experiments/results/` (gitignored).

> **Erratum (2026-11-28, found while building E8).** Two bugs affected the tables below.
> 1. `paired_bootstrap_gap` mis-weighted the *overall* statistic, because it sorted group means before weighting them by group size. Worst-group and worst-5 CIs were unaffected.
> 2. LLMRouterBench voted accuracy under-counted free-form questions that have several distinct correct strings.
>
> The fixed E2/E4 summaries (`e02_summary*.json`, `e04_summary*.json`) are committed and E5 is being rerun. The O1–O4 verdicts are unchanged. See `notes/e08_results.md`.

## Scorecard

| criterion | result | verdict |
|---|---|---|
| **O1**: clear answer on E1 with CIs | Empirical joint failure sits **between** the two models. Pairwise max-ent over-predicts it (R_emp/R_pair = 0.96 / 0.88 / 0.82 at k = 3 / 5 / 8, all CIs < 1). 2PL IRT under-predicts it (R_emp/R_IRT = 1.07 / 1.11 / 1.19, all CIs > 1). Per subject (k = 5), **0/57** subjects show empirical joint failure above both pairwise and IRT with CI > 1, and 0/57 above pairwise alone. | **answered (negative for the "beyond pairwise" hypothesis)** |
| **O2**: top-k loses ≥ 2 pp worst-group coverage | HELM: +10.7 / +15.1 / +17.4 pp for coverage selection over top-k at k = 3 / 5 / 8, all CIs > 0. At k = 2 the point estimate is +2.3 but the CI crosses 0. LLMRouterBench: no difference (−1.2 to +0.1 pp, CIs cross 0). | **pass on HELM (k ≥ 3); fail on LLMRouterBench** |
| **O3**: KPES-2/3 ≥ +2 pp worst-group coverage over the best of Turkmen / C-MoA / Saturate, ≤ 1.5 pp average loss | HELM: −4.0 to +0.9 pp. LLMRouterBench: −1.6 to +1.6 pp. Every CI crosses 0. Against the strongest of *all* baselines, KPES-2/3 are never ahead by 2 pp. | **fail** |
| **O4**: KPES-3 beats KPES-2 at n_cal ≤ 250 | HELM: −1.6 to +1.0 pp, no cell's CI above 0, identical ensembles in 64–96% of replicates. LLMRouterBench: −0.4 to +0.5 pp, identical in 46–90%. One of its 24 cells has a CI just above 0 (skewed, n_cal = 100, k = 2: +0.5 pp, CI [+0.05, +1.3], replicate mean +0.5 ± 0.5 SE), about what chance predicts across 24 cells. | **fail** |

**Pattern in the results.** On HELM, a model's accuracy is a poor guide to worst-subject coverage, so coverage-aware selection matters (O2). Explicitly minimising the *worst calibration group* does not carry over to test, however. With 57 subjects of 20–300 test questions each, the worst group on calibration is not the worst group on test. The simplest pooled method generalises best: pairwise error-diversity, which adds the model least error-correlated with the current set. Under scarce calibration it beats KPES-2 on HELM by **0.4–7.3 pp** worst-group coverage, typically 3–7 pp at k ≥ 5 (Table E; the CI excludes 0 in 19/20 cells at k ∈ {5, 8}). KPES-3's uncertainty bonus is too weak to change which group is worst, so it collapses onto KPES-2. On LLMRouterBench (20 open 7–9B models, 18 datasets as groups) every selector lies within about ±2 pp worst-group coverage. That pool is too homogeneous for selection to matter much.

**Voted accuracy.** Coverage gains do not transfer. On HELM at k = 8, plurality vote is 0.887 for top-k, 0.853 for greedy coverage, 0.803 for KPES-2 and 0.839 for pairwise-diverse. Coverage-selected ensembles add the right answer but get outvoted on it, which is the suppression mechanism (Direction C).

## Protocol

- **Splits.** 80/20 question split stratified by group, seeds 0–4. Selection sees calibration labels only. Metrics are averaged over seeds on the test split. Groups are the 57 MMLU subjects (HELM) or the 18 datasets (LLMRouterBench).
- **Metrics.** Oracle coverage (≥ 1 model correct) and plurality-vote accuracy (ties go to the member with the best calibration accuracy; unparseable answers do not vote). Each is reported overall, for the worst group, and as the mean of the worst 5 groups.
- **Bootstrap.** 1,000 paired question-level resamples, stratified by group, of the difference averaged over seeds or replicates. **Caveat:** percentile CIs for worst-group (min) statistics are biased, so in a few cells the point estimate falls outside its CI. CIs here are conditional on the selected ensembles. Selection variance across splits is shown by the replicate statistics in `e05_summary*.json`.
- **E5 calibration subsets.** n_cal ∈ {50, 100, 250, 500, 1000} questions drawn from the calibration pool, 5 splits × 10 draws = 50 replicates. "Natural" draws are uniform, so groups keep their unequal MMLU proportions. "Skewed" draws weight questions by group size, so group share ∝ n_g². Test is always the full 20% split.
- **Methods.**
  - **E2 baselines:** best single, top-k, random-k (mean of 20 draws), pairwise error-diversity, greedy max-coverage, exact max-coverage. Exact covers all models for k ≤ 3, the top-30 pool at k = 5, and all models whenever C(M, k) ≤ 200k.
  - **E4 competitors (`src/kpes/select/competitors.py`):**
    - **Turkmen greedy MI.** Score = Î(Y;X_j) − Î(X_j;X_S) + Î(E_j;E_S) (Eq. 13 of 2602.08003), plug-in MI, joint over S. Deviations: native multi-way answers; observed-tuple encoding for X_S; evaluated with plurality vote instead of their MAP decoder.
    - **C-MoA truth-prediction greedy**, using calibration accuracy of plurality vote.
    - **Saturate** (max-min group coverage, budget exactly k).
    - **CVaR-over-groups greedy** (α = 0.1).
  - **Ours (`src/kpes/select/robust.py`):**
    - **KPES-2:** empirical worst-group joint failure, minimised by swap local search from three starts. It matches exhaustive search on calibration at k ≤ 3.
    - **KPES-3:** beta-binomial score shrunk toward the other groups' pooled rate (τ = 2) plus a 0.9-quantile bonus. Absent groups keep the pooled prior.
    - **Ablations:** shrink-only, τ = 0 (Jeffreys), and raw Clopper–Pearson at 0.9.
- **Fixed in advance.** Hyperparameters were set before running and not tuned.
- **R1.** 2PL IRT (d = 1), item parameters cross-fitted over 5 model folds, subsets drawn within a fold. Max-ent is refitted in every bootstrap resample. IRT item parameters are held fixed within the bootstrap, so its CIs are too narrow. IPF is capped at 1,000 sweeps. The max moment residual is logged: ≤ 7e-4 globally and up to 6e-3 in some small-subject resamples with empty pattern cells. Point estimates are far from these tolerances.

## R1 (E1b): pairwise max-ent vs 2PL IRT vs empirical joint failure (HELM MMLU)

| k | subsets | R_emp | R_pair | R_IRT | R_emp / R_pair [95% CI] | R_emp / R_IRT [95% CI] |
|---|---|---|---|---|---|---|
| 3 | 100 | 0.1005 | 0.1048 | 0.0938 | 0.959 [0.956, 0.962] | 1.072 [1.068, 1.076] |
| 5 | 100 | 0.0645 | 0.0733 | 0.0581 | 0.880 [0.870, 0.891] | 1.110 [1.104, 1.116] |
| 8 | 20 | 0.0439 | 0.0537 | 0.0369 | 0.818 [0.797, 0.838] | 1.191 [1.177, 1.206] |

Per subject (k = 5, 20 subsets, 1,000 resamples):
- Pairwise is the closer model in 40/57 subjects and IRT in 17/57.
- Median R_emp/R_pair is 0.92. In 21/57 subjects the pairwise CI is entirely below 1, and in 0/57 entirely above 1.
- Median R_emp/R_IRT is 1.13. In 37/57 subjects the IRT CI is entirely above 1, and in 0/57 entirely below 1.
- **0/57 subjects** show statistically significant excess over both models (CI > 1 for both ratios). Six subjects have *point estimates* above both: high_school_biology, high_school_geography, high_school_government_and_politics, moral_disputes, us_foreign_policy and virology. In every one of them the *pairwise* CI includes 1, so none exceeds the pairwise prediction significantly.
- The highest pairwise ratios are us_foreign_policy (1.14, CI [0.81, 1.33]) and high_school_biology (1.04, CI [0.96, 1.15]). Both CIs include 1.

**Reading.** A one-factor latent-difficulty model leaves too little joint failure, and an Ising model leaves too much. Errors are more concentrated than "one ability × one difficulty" predicts, but less than a pairwise model extrapolates. Nothing in this data supports a "hidden higher-order risk beyond pairwise" claim, globally or within any subject. E1 is a clean negative or diagnostic result. A 2–3 factor IRT, already supported in `part_irt`, is the natural next model if E1 stays in the paper.

## R2 (E2) and R3 (E4): HELM MMLU, full calibration (≈ 11.2k questions)
### Table A. Test metrics at full calibration (mean of 5 seeds): cov / covW / covW5 / vote / voteW

| method | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|
| best_single | 0.874 / 0.505 / 0.620 / 0.874 / 0.505 | 0.874 / 0.505 / 0.620 / 0.874 / 0.505 | 0.874 / 0.505 / 0.620 / 0.874 / 0.505 | 0.874 / 0.505 / 0.620 / 0.874 / 0.505 |
| random_k | 0.853 / 0.504 / 0.593 / 0.790 / 0.381 | 0.894 / 0.573 / 0.666 / 0.788 / 0.377 | 0.935 / 0.656 / 0.756 / 0.812 / 0.408 | 0.957 / 0.704 / 0.810 / 0.819 / 0.409 |
| topk_accuracy | 0.897 / 0.558 / 0.669 / 0.874 / 0.505 | 0.930 / 0.591 / 0.743 / 0.881 / 0.509 | 0.948 / 0.629 / 0.778 / 0.884 / 0.550 | 0.958 / 0.630 / 0.798 / 0.887 / 0.551 |
| pairwise_diverse | 0.909 / 0.635 / 0.724 / 0.874 / 0.505 | 0.935 / 0.695 / 0.778 / 0.789 / 0.424 | 0.963 / 0.781 / 0.853 / 0.773 / 0.373 | 0.980 / 0.822 / 0.899 / 0.839 / 0.471 |
| greedy_coverage | 0.920 / 0.581 / 0.720 / 0.874 / 0.505 | 0.940 / 0.683 / 0.782 / 0.872 / 0.537 | 0.966 / 0.780 / 0.852 / 0.864 / 0.517 | 0.978 / 0.804 / 0.887 / 0.853 / 0.497 |
| exact_coverage | 0.920 / 0.581 / 0.720 / 0.874 / 0.505 | 0.939 / 0.698 / 0.787 / 0.873 / 0.527 | 0.954 / 0.673 / 0.795 / 0.881 / 0.535 | — |
| turkmen_greedy_mi | 0.920 / 0.609 / 0.733 / 0.874 / 0.505 | 0.938 / 0.621 / 0.765 / 0.871 / 0.521 | 0.964 / 0.745 / 0.845 / 0.873 / 0.529 | 0.973 / 0.776 / 0.866 / 0.884 / 0.521 |
| cmoa_truth_prediction | 0.897 / 0.558 / 0.669 / 0.874 / 0.505 | 0.929 / 0.619 / 0.754 / 0.880 / 0.522 | 0.949 / 0.629 / 0.781 / 0.885 / 0.542 | 0.964 / 0.698 / 0.827 / 0.887 / 0.538 |
| saturate | 0.896 / 0.611 / 0.721 / 0.863 / 0.487 | 0.928 / 0.655 / 0.770 / 0.820 / 0.423 | 0.955 / 0.772 / 0.838 / 0.842 / 0.457 | 0.973 / 0.811 / 0.875 / 0.854 / 0.472 |
| cvar_groups_greedy | 0.920 / 0.575 / 0.720 / 0.871 / 0.444 | 0.940 / 0.677 / 0.793 / 0.870 / 0.481 | 0.963 / 0.770 / 0.855 / 0.862 / 0.487 | 0.977 / 0.798 / 0.878 / 0.841 / 0.447 |
| kpes2 | 0.905 / 0.571 / 0.704 / 0.870 / 0.484 | 0.920 / 0.657 / 0.761 / 0.800 / 0.415 | 0.950 / 0.769 / 0.834 / 0.807 / 0.390 | 0.973 / 0.791 / 0.872 / 0.803 / 0.419 |
| kpes3 | 0.903 / 0.571 / 0.704 / 0.868 / 0.447 | 0.924 / 0.663 / 0.766 / 0.809 / 0.410 | 0.948 / 0.759 / 0.832 / 0.803 / 0.390 | 0.973 / 0.791 / 0.872 / 0.803 / 0.419 |

### Table B. O2: best coverage selector minus top-k (pp, paired bootstrap 95% CI)

| k | coverage method | Δ worst-group cov | Δ overall cov | Δ overall vote | ≥ 2 pp? |
|---|---|---|---|---|---|
| 2 | greedy_coverage | +2.3 [-2.0, +9.6] | +2.0 [+1.6, +2.3] | +0.0 [+0.0, +0.0] | point estimate only, CI crosses 0 |
| 3 | exact_coverage | +10.7 [+2.2, +14.9] | +0.7 [+0.3, +0.9] | -0.6 [-1.0, -0.2] | yes |
| 5 | greedy_coverage | +15.1 [+6.5, +19.2] | +1.2 [+0.9, +1.5] | -1.7 [-2.1, -1.3] | yes |
| 8 | greedy_coverage | +17.4 [+9.8, +21.7] | +1.4 [+1.2, +1.7] | -2.9 [-3.4, -2.5] | yes |

### Table C. O3: KPES-2/3 minus reference (pp, paired bootstrap 95% CI)

| k | ours | reference | Δ worst cov | Δ worst-5 cov | Δ overall cov | Δ overall vote | pass |
|---|---|---|---|---|---|---|---|
| 2 | kpes2 | pairwise_diverse | -6.3 [-10.7, +2.2] | -2.0 [-4.5, +0.9] | -0.4 [-0.7, -0.1] | -0.3 [-0.7, +0.1] | no |
| 2 | kpes2 | saturate | -4.0 [-9.3, +5.3] | -1.7 [-4.3, +1.7] | +0.2 [-0.2, +0.6] | +0.1 [-0.4, +0.6] | no |
| 2 | kpes3 | pairwise_diverse | -6.3 [-11.8, +2.0] | -2.0 [-4.5, +1.2] | -0.4 [-0.8, -0.0] | -0.3 [-0.8, +0.2] | no |
| 2 | kpes3 | saturate | -4.0 [-8.0, +3.0] | -1.7 [-3.1, +1.1] | +0.2 [-0.1, +0.5] | +0.1 [-0.3, +0.5] | no |
| 3 | kpes2 | exact_coverage | -4.1 [-10.8, +4.4] | -2.6 [-6.6, -0.3] | -1.5 [-1.8, -1.0] | -7.0 [-7.8, -6.4] | no |
| 3 | kpes2 | saturate | +0.2 [-7.0, +7.4] | -0.9 [-4.4, +1.1] | -1.0 [-1.2, -0.5] | -2.3 [-3.0, -1.8] | no |
| 3 | kpes3 | exact_coverage | -3.5 [-10.0, +4.6] | -2.2 [-5.7, +0.3] | -1.2 [-1.6, -0.8] | -6.3 [-7.1, -5.8] | no |
| 3 | kpes3 | saturate | +0.8 [-6.2, +8.3] | -0.4 [-3.8, +1.8] | -0.7 [-1.0, -0.3] | -1.6 [-2.3, -1.1] | no |
| 5 | kpes2 | pairwise_diverse | -1.1 [-8.5, +4.5] | -1.9 [-4.7, +0.5] | -0.9 [-1.1, -0.5] | +3.2 [+2.5, +4.0] | no |
| 5 | kpes2 | saturate | -0.3 [-5.2, +4.9] | -0.5 [-2.7, +1.4] | -0.5 [-0.6, -0.2] | -2.9 [-3.4, -2.4] | no |
| 5 | kpes3 | pairwise_diverse | -2.1 [-9.4, +3.9] | -2.1 [-4.8, +0.3] | -1.0 [-1.3, -0.6] | +2.7 [+2.0, +3.5] | no |
| 5 | kpes3 | saturate | -1.3 [-5.6, +4.1] | -0.6 [-2.9, +1.1] | -0.6 [-0.7, -0.3] | -3.5 [-4.0, -2.9] | no |
| 8 | kpes2 | pairwise_diverse | -3.2 [-9.7, +1.3] | -2.6 [-4.2, -0.3] | -0.4 [-0.5, -0.2] | -3.0 [-3.6, -2.4] | no |
| 8 | kpes2 | saturate | -2.0 [-5.7, +3.3] | -0.3 [-1.7, +2.2] | +0.2 [+0.0, +0.4] | -4.1 [-4.6, -3.5] | no |
| 8 | kpes3 | pairwise_diverse | -3.2 [-9.7, +1.3] | -2.6 [-4.2, -0.3] | -0.4 [-0.5, -0.2] | -3.0 [-3.6, -2.4] | no |
| 8 | kpes3 | saturate | -2.0 [-5.7, +3.3] | -0.3 [-1.7, +2.2] | +0.2 [+0.0, +0.4] | -4.1 [-4.6, -3.5] | no |


**Notes.**
- The strongest worst-group baseline is pairwise-diverse (k = 2, 5, 8) or exact max-coverage (k = 3). Saturate is the best named competitor at every k.
- KPES-2 reaches the exact calibration optimum, so the shortfall is generalisation, not search.
- The test worst group is often virology. Even all 79 models together cover only 0.873 of virology questions there, which is consistent with known MMLU label errors. That ceiling limits every worst-group number on HELM.

## R4 (E5): scarce calibration, HELM MMLU
### Table D (natural). O4: KPES-3 minus KPES-2 worst-group cov, pp [CI]; share of replicates with identical selection

| n_cal | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|
| 50 | -0.4 [-1.0, +0.2]; same 92% | -0.1 [-0.8, +0.6]; same 92% | -0.2 [-0.6, +0.3]; same 94% | +0.0 [-0.5, +0.4]; same 96% |
| 100 | -0.0 [-0.5, +0.4]; same 96% | +0.2 [-0.4, +0.8]; same 92% | -0.4 [-0.7, +0.5]; same 90% | -0.2 [-0.6, +0.3]; same 92% |
| 250 | +0.3 [-0.7, +1.2]; same 82% | -0.2 [-0.9, +1.1]; same 80% | +0.1 [-0.9, +1.2]; same 74% | -0.3 [-0.9, +1.0]; same 72% |
| 500 | +1.1 [+0.0, +2.1]; same 78% | +0.3 [-0.8, +1.2]; same 78% | +0.0 [-1.2, +1.1]; same 72% | +0.0 [-0.9, +0.8]; same 78% |
| 1000 | +0.4 [-0.7, +1.5]; same 82% | -0.6 [-1.3, +1.2]; same 62% | -0.3 [-1.2, +0.7]; same 70% | -0.2 [-1.3, +0.6]; same 74% |

### Table E (natural). Worst-group test coverage by method; last column KPES-2 minus best reference, pp [CI]

| n_cal | k | KPES-2 | KPES-3 | CP | τ=0 | shrink | top-k | best reference | KPES-2 − best ref |
|---|---|---|---|---|---|---|---|---|---|
| 50 | 2 | 0.565 | 0.561 | 0.564 | 0.561 | 0.562 | 0.562 | saturate 0.572 | -0.7 [-2.5, +1.0] |
| 50 | 3 | 0.625 | 0.624 | 0.626 | 0.626 | 0.624 | 0.612 | pairwise_diverse 0.648 | -2.3 [-4.6, +0.0] |
| 50 | 5 | 0.674 | 0.672 | 0.676 | 0.674 | 0.673 | 0.645 | pairwise_diverse 0.728 | -5.4 [-7.1, -3.0] |
| 50 | 8 | 0.731 | 0.731 | 0.730 | 0.731 | 0.731 | 0.668 | pairwise_diverse 0.778 | -4.7 [-6.8, -3.0] |
| 100 | 2 | 0.579 | 0.579 | 0.573 | 0.579 | 0.584 | 0.577 | pairwise_diverse 0.590 | -1.0 [-3.2, +1.0] |
| 100 | 3 | 0.628 | 0.630 | 0.626 | 0.627 | 0.630 | 0.604 | pairwise_diverse 0.675 | -4.7 [-6.1, -1.5] |
| 100 | 5 | 0.695 | 0.691 | 0.694 | 0.695 | 0.695 | 0.630 | pairwise_diverse 0.746 | -5.1 [-6.5, -2.5] |
| 100 | 8 | 0.726 | 0.724 | 0.723 | 0.727 | 0.727 | 0.654 | pairwise_diverse 0.797 | -7.1 [-8.6, -5.0] |
| 250 | 2 | 0.572 | 0.575 | 0.572 | 0.568 | 0.579 | 0.574 | pairwise_diverse 0.612 | -4.0 [-6.1, -1.6] |
| 250 | 3 | 0.643 | 0.640 | 0.640 | 0.644 | 0.647 | 0.603 | pairwise_diverse 0.696 | -5.3 [-6.6, -2.3] |
| 250 | 5 | 0.701 | 0.702 | 0.706 | 0.704 | 0.700 | 0.625 | pairwise_diverse 0.773 | -7.1 [-8.0, -4.0] |
| 250 | 8 | 0.755 | 0.752 | 0.755 | 0.757 | 0.754 | 0.637 | pairwise_diverse 0.806 | -5.1 [-6.8, -3.4] |
| 500 | 2 | 0.576 | 0.587 | 0.573 | 0.575 | 0.577 | 0.575 | pairwise_diverse 0.616 | -4.0 [-6.1, -1.6] |
| 500 | 3 | 0.643 | 0.646 | 0.633 | 0.638 | 0.657 | 0.604 | pairwise_diverse 0.685 | -4.2 [-5.8, -1.3] |
| 500 | 5 | 0.726 | 0.726 | 0.729 | 0.734 | 0.733 | 0.630 | pairwise_diverse 0.763 | -3.7 [-5.0, -1.2] |
| 500 | 8 | 0.776 | 0.777 | 0.780 | 0.778 | 0.775 | 0.636 | pairwise_diverse 0.818 | -4.2 [-5.5, -2.2] |
| 1000 | 2 | 0.582 | 0.585 | 0.576 | 0.586 | 0.574 | 0.571 | pairwise_diverse 0.618 | -3.6 [-5.5, -0.9] |
| 1000 | 3 | 0.643 | 0.637 | 0.637 | 0.631 | 0.649 | 0.603 | pairwise_diverse 0.680 | -3.8 [-4.8, -0.3] |
| 1000 | 5 | 0.736 | 0.733 | 0.730 | 0.731 | 0.738 | 0.630 | pairwise_diverse 0.766 | -3.0 [-3.9, -0.2] |
| 1000 | 8 | 0.785 | 0.783 | 0.792 | 0.791 | 0.782 | 0.634 | pairwise_diverse 0.822 | -3.7 [-5.1, -1.9] |

### Table D (skewed). O4: KPES-3 minus KPES-2 worst-group cov, pp [CI]; share of replicates with identical selection

| n_cal | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|
| 50 | -0.6 [-1.6, +0.6]; same 78% | +0.2 [-0.5, +1.1]; same 84% | +0.1 [-0.6, +1.0]; same 86% | +0.0 [-0.5, +0.7]; same 94% |
| 100 | +0.1 [-0.9, +1.1]; same 78% | -1.6 [-2.6, -0.0]; same 78% | +0.2 [-0.8, +0.9]; same 80% | +0.1 [-0.7, +0.8]; same 82% |
| 250 | +1.0 [-0.3, +1.7]; same 86% | -0.6 [-1.8, +0.8]; same 66% | -0.4 [-1.4, +0.6]; same 64% | +0.5 [-0.5, +1.3]; same 72% |
| 500 | +0.9 [+0.0, +1.9]; same 86% | -0.3 [-1.3, +0.9]; same 80% | +0.4 [-1.0, +1.1]; same 72% | -0.2 [-1.1, +0.8]; same 70% |
| 1000 | +0.4 [-0.9, +1.5]; same 82% | -0.8 [-1.5, +1.0]; same 78% | +0.4 [-0.9, +1.5]; same 74% | -0.3 [-1.3, +0.6]; same 64% |

### Table E (skewed). Worst-group test coverage by method; last column KPES-2 minus best reference, pp [CI]

| n_cal | k | KPES-2 | KPES-3 | CP | τ=0 | shrink | top-k | best reference | KPES-2 − best ref |
|---|---|---|---|---|---|---|---|---|---|
| 50 | 2 | 0.573 | 0.567 | 0.567 | 0.566 | 0.568 | 0.562 | greedy_coverage 0.577 | -0.4 [-2.9, +1.0] |
| 50 | 3 | 0.629 | 0.631 | 0.631 | 0.631 | 0.630 | 0.597 | pairwise_diverse 0.644 | -1.5 [-3.5, +1.0] |
| 50 | 5 | 0.671 | 0.671 | 0.671 | 0.670 | 0.670 | 0.634 | pairwise_diverse 0.727 | -5.6 [-7.3, -2.6] |
| 50 | 8 | 0.717 | 0.717 | 0.719 | 0.718 | 0.718 | 0.657 | pairwise_diverse 0.790 | -7.3 [-8.7, -4.8] |
| 100 | 2 | 0.557 | 0.558 | 0.556 | 0.557 | 0.558 | 0.567 | pairwise_diverse 0.575 | -1.9 [-4.9, -0.3] |
| 100 | 3 | 0.641 | 0.625 | 0.625 | 0.631 | 0.632 | 0.594 | pairwise_diverse 0.656 | -1.5 [-3.8, +0.6] |
| 100 | 5 | 0.702 | 0.704 | 0.704 | 0.705 | 0.702 | 0.628 | pairwise_diverse 0.746 | -4.4 [-5.6, -1.7] |
| 100 | 8 | 0.733 | 0.734 | 0.735 | 0.735 | 0.734 | 0.648 | pairwise_diverse 0.798 | -6.5 [-7.7, -4.2] |
| 250 | 2 | 0.557 | 0.567 | 0.562 | 0.560 | 0.559 | 0.560 | pairwise_diverse 0.583 | -2.6 [-5.3, -0.8] |
| 250 | 3 | 0.621 | 0.614 | 0.612 | 0.615 | 0.616 | 0.598 | pairwise_diverse 0.665 | -4.4 [-5.8, -1.3] |
| 250 | 5 | 0.710 | 0.706 | 0.704 | 0.706 | 0.709 | 0.625 | pairwise_diverse 0.742 | -3.2 [-4.6, -0.3] |
| 250 | 8 | 0.744 | 0.749 | 0.752 | 0.746 | 0.746 | 0.640 | pairwise_diverse 0.803 | -5.9 [-7.0, -3.3] |
| 500 | 2 | 0.568 | 0.577 | 0.574 | 0.571 | 0.580 | 0.558 | pairwise_diverse 0.593 | -2.6 [-5.6, -0.9] |
| 500 | 3 | 0.639 | 0.635 | 0.634 | 0.643 | 0.636 | 0.595 | pairwise_diverse 0.671 | -3.2 [-4.3, +0.4] |
| 500 | 5 | 0.714 | 0.718 | 0.716 | 0.721 | 0.718 | 0.628 | pairwise_diverse 0.748 | -3.4 [-4.1, -0.3] |
| 500 | 8 | 0.785 | 0.782 | 0.783 | 0.783 | 0.780 | 0.636 | pairwise_diverse 0.806 | -2.1 [-3.3, -0.2] |
| 1000 | 2 | 0.572 | 0.576 | 0.573 | 0.578 | 0.573 | 0.558 | pairwise_diverse 0.592 | -2.0 [-4.8, -0.2] |
| 1000 | 3 | 0.638 | 0.630 | 0.633 | 0.625 | 0.641 | 0.600 | pairwise_diverse 0.672 | -3.4 [-5.2, -0.4] |
| 1000 | 5 | 0.735 | 0.739 | 0.727 | 0.736 | 0.728 | 0.622 | pairwise_diverse 0.755 | -2.0 [-3.8, -0.2] |
| 1000 | 8 | 0.786 | 0.783 | 0.782 | 0.783 | 0.784 | 0.634 | pairwise_diverse 0.800 | -1.4 [-2.7, +0.2] |

## R5: LLMRouterBench (20 open 7–9B models in all 18 binary-scored datasets; groups = datasets; 14,041 questions)

### Table A-LRB. Test metrics at full calibration (mean of 5 seeds): cov / covW / covW5 / vote / voteW

| method | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|
| best_single | 0.714 / 0.370 / 0.516 / 0.542 / 0.009 | 0.714 / 0.370 / 0.516 / 0.542 / 0.009 | 0.714 / 0.370 / 0.516 / 0.542 / 0.009 | 0.714 / 0.370 / 0.516 / 0.542 / 0.009 |
| random_k | 0.701 / 0.311 / 0.460 / 0.495 / 0.029 | 0.769 / 0.432 / 0.560 / 0.516 / 0.033 | 0.827 / 0.553 / 0.661 / 0.538 / 0.035 | 0.870 / 0.643 / 0.733 / 0.565 / 0.044 |
| topk_accuracy | 0.789 / 0.450 / 0.613 / 0.544 / 0.027 | 0.822 / 0.521 / 0.665 / 0.564 / 0.031 | 0.855 / 0.594 / 0.715 / 0.573 / 0.034 | 0.886 / 0.658 / 0.770 / 0.584 / 0.038 |
| pairwise_diverse | 0.767 / 0.459 / 0.591 / 0.542 / 0.009 | 0.799 / 0.522 / 0.636 / 0.523 / 0.010 | 0.823 / 0.590 / 0.667 / 0.525 / 0.010 | 0.866 / 0.662 / 0.739 / 0.551 / 0.035 |
| greedy_coverage | 0.789 / 0.450 / 0.613 / 0.544 / 0.027 | 0.829 / 0.511 / 0.681 / 0.550 / 0.034 | 0.864 / 0.583 / 0.728 / 0.561 / 0.033 | 0.890 / 0.655 / 0.767 / 0.576 / 0.040 |
| exact_coverage | 0.789 / 0.450 / 0.613 / 0.544 / 0.027 | 0.830 / 0.514 / 0.682 / 0.552 / 0.037 | 0.868 / 0.583 / 0.730 / 0.564 / 0.039 | 0.891 / 0.659 / 0.768 / 0.576 / 0.040 |
| turkmen_greedy_mi | 0.769 / 0.485 / 0.601 / 0.542 / 0.009 | 0.821 / 0.541 / 0.670 / 0.551 / 0.032 | 0.845 / 0.590 / 0.705 / 0.561 / 0.038 | 0.878 / 0.665 / 0.760 / 0.580 / 0.045 |
| cmoa_truth_prediction | 0.790 / 0.453 / 0.611 / 0.545 / 0.028 | 0.821 / 0.508 / 0.662 / 0.564 / 0.032 | 0.854 / 0.591 / 0.720 / 0.585 / 0.035 | 0.883 / 0.652 / 0.765 / 0.590 / 0.049 |
| saturate | 0.787 / 0.468 / 0.615 / 0.543 / 0.010 | 0.820 / 0.517 / 0.662 / 0.550 / 0.012 | 0.856 / 0.591 / 0.712 / 0.556 / 0.018 | 0.880 / 0.672 / 0.749 / 0.568 / 0.028 |
| cvar_groups_greedy | 0.790 / 0.468 / 0.619 / 0.543 / 0.010 | 0.823 / 0.537 / 0.668 / 0.552 / 0.010 | 0.861 / 0.599 / 0.732 / 0.573 / 0.036 | 0.883 / 0.656 / 0.766 / 0.578 / 0.043 |
| kpes2 | 0.759 / 0.482 / 0.578 / 0.535 / 0.040 | 0.797 / 0.529 / 0.624 / 0.537 / 0.032 | 0.845 / 0.607 / 0.702 / 0.561 / 0.052 | 0.879 / 0.676 / 0.755 / 0.610 / 0.101 |
| kpes3 | 0.761 / 0.491 / 0.589 / 0.538 / 0.031 | 0.799 / 0.525 / 0.630 / 0.539 / 0.022 | 0.845 / 0.607 / 0.702 / 0.561 / 0.052 | 0.879 / 0.676 / 0.755 / 0.610 / 0.101 |

### Table B-LRB. O2: best coverage selector minus top-k (pp, paired bootstrap 95% CI)

| k | coverage method | Δ worst-group cov | Δ overall cov | Δ overall vote | ≥ 2 pp? |
|---|---|---|---|---|---|
| 2 | greedy_coverage | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | no |
| 3 | exact_coverage | -0.7 [-3.0, +1.6] | +1.0 [+0.7, +1.8] | -1.2 [-1.7, -0.7] | no |
| 5 | greedy_coverage | -1.2 [-3.6, +1.5] | +1.1 [+0.5, +1.8] | -1.3 [-1.9, -0.8] | no |
| 8 | exact_coverage | +0.1 [-1.9, +1.6] | +0.4 [+0.0, +0.8] | -0.7 [-1.1, -0.3] | no |

### Table C-LRB. O3: KPES-2/3 minus reference (pp, paired bootstrap 95% CI)

| k | ours | reference | Δ worst cov | Δ worst-5 cov | Δ overall cov | Δ overall vote | pass |
|---|---|---|---|---|---|---|---|
| 2 | kpes2 | turkmen_greedy_mi | -0.3 [-4.8, +2.2] | -2.4 [-4.3, -0.5] | -1.5 [-2.3, -0.4] | -0.5 [-1.6, +0.4] | no |
| 2 | kpes2 | turkmen_greedy_mi | -0.3 [-4.8, +2.2] | -2.4 [-4.3, -0.5] | -1.5 [-2.3, -0.4] | -0.5 [-1.6, +0.4] | no |
| 2 | kpes3 | turkmen_greedy_mi | +0.6 [-4.4, +3.1] | -1.3 [-3.7, +0.3] | -1.5 [-2.5, -0.6] | -0.7 [-1.8, +0.2] | no |
| 2 | kpes3 | turkmen_greedy_mi | +0.6 [-4.4, +3.1] | -1.3 [-3.7, +0.3] | -1.5 [-2.5, -0.6] | -0.7 [-1.8, +0.2] | no |
| 3 | kpes2 | turkmen_greedy_mi | -1.2 [-7.5, +1.2] | -4.6 [-6.7, -2.4] | -2.8 [-3.6, -1.9] | -2.4 [-3.5, -1.4] | no |
| 3 | kpes2 | turkmen_greedy_mi | -1.2 [-7.5, +1.2] | -4.6 [-6.7, -2.4] | -2.8 [-3.6, -1.9] | -2.4 [-3.5, -1.4] | no |
| 3 | kpes3 | turkmen_greedy_mi | -1.6 [-7.7, +1.0] | -4.1 [-6.3, -1.9] | -2.5 [-3.3, -1.6] | -2.3 [-3.3, -1.3] | no |
| 3 | kpes3 | turkmen_greedy_mi | -1.6 [-7.7, +1.0] | -4.1 [-6.3, -1.9] | -2.5 [-3.3, -1.6] | -2.3 [-3.3, -1.3] | no |
| 5 | kpes2 | cvar_groups_greedy | +0.9 [-3.1, +2.4] | -3.0 [-4.3, -1.9] | -2.0 [-2.5, -1.4] | -2.0 [-2.7, -1.0] | no |
| 5 | kpes2 | cmoa_truth_prediction | +1.6 [-2.5, +3.7] | -1.9 [-3.7, -0.6] | -1.3 [-2.0, -0.8] | -3.0 [-3.8, -2.1] | no |
| 5 | kpes3 | cvar_groups_greedy | +0.9 [-3.1, +2.4] | -3.0 [-4.3, -1.9] | -2.0 [-2.5, -1.4] | -2.0 [-2.7, -1.0] | no |
| 5 | kpes3 | cmoa_truth_prediction | +1.6 [-2.5, +3.7] | -1.9 [-3.7, -0.6] | -1.3 [-2.0, -0.8] | -3.0 [-3.8, -2.1] | no |
| 8 | kpes2 | saturate | +0.4 [-1.9, +3.5] | +0.6 [-0.6, +2.0] | +0.3 [-0.1, +0.8] | +2.8 [+1.8, +3.5] | no |
| 8 | kpes2 | saturate | +0.4 [-1.9, +3.5] | +0.6 [-0.6, +2.0] | +0.3 [-0.1, +0.8] | +2.8 [+1.8, +3.5] | no |
| 8 | kpes3 | saturate | +0.4 [-1.9, +3.5] | +0.6 [-0.6, +2.0] | +0.3 [-0.1, +0.8] | +2.8 [+1.8, +3.5] | no |
| 8 | kpes3 | saturate | +0.4 [-1.9, +3.5] | +0.6 [-0.6, +2.0] | +0.3 [-0.1, +0.8] | +2.8 [+1.8, +3.5] | no |

### Table D-LRB (natural). O4: KPES-3 minus KPES-2 worst-group cov, pp [CI]; share of replicates with identical selection

| n_cal | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|
| 50 | -0.1 [-0.4, +0.3]; same 90% | -0.4 [-0.6, +0.3]; same 86% | +0.0 [-0.3, +0.5]; same 82% | -0.0 [-0.2, +0.2]; same 84% |
| 100 | -0.0 [-0.6, +0.5]; same 84% | -0.2 [-0.7, +0.4]; same 72% | +0.2 [-0.5, +0.5]; same 80% | +0.1 [-0.3, +0.4]; same 72% |
| 250 | -0.1 [-0.6, +0.6]; same 74% | +0.2 [-0.4, +0.9]; same 66% | +0.1 [-0.4, +0.7]; same 82% | +0.1 [-0.3, +0.5]; same 68% |
| 500 | -0.6 [-1.3, +0.2]; same 56% | -0.0 [-0.5, +0.7]; same 60% | -0.0 [-0.4, +0.7]; same 58% | -0.0 [-0.4, +0.5]; same 62% |
| 1000 | -0.6 [-1.2, +0.3]; same 56% | -0.7 [-1.4, +0.1]; same 52% | -0.4 [-0.8, +0.3]; same 44% | -0.2 [-0.6, +0.3]; same 52% |

### Table E-LRB (natural). Worst-group test coverage by method; last column KPES-2 minus best reference, pp [CI]

| n_cal | k | KPES-2 | KPES-3 | CP | τ=0 | shrink | top-k | best reference | KPES-2 − best ref |
|---|---|---|---|---|---|---|---|---|---|
| 50 | 2 | 0.460 | 0.459 | 0.458 | 0.458 | 0.465 | 0.455 | greedy_coverage 0.467 | -0.7 [-2.0, -0.0] |
| 50 | 3 | 0.521 | 0.517 | 0.520 | 0.520 | 0.520 | 0.517 | pairwise_diverse 0.523 | -0.3 [-0.9, +1.3] |
| 50 | 5 | 0.603 | 0.603 | 0.606 | 0.603 | 0.602 | 0.591 | pairwise_diverse 0.607 | -0.5 [-0.6, +1.5] |
| 50 | 8 | 0.669 | 0.669 | 0.669 | 0.669 | 0.670 | 0.657 | pairwise_diverse 0.666 | +0.3 [+0.3, +2.3] |
| 100 | 2 | 0.457 | 0.457 | 0.455 | 0.455 | 0.459 | 0.457 | greedy_coverage 0.462 | -0.5 [-1.7, +0.5] |
| 100 | 3 | 0.527 | 0.526 | 0.524 | 0.526 | 0.524 | 0.518 | turkmen_greedy_mi 0.530 | -0.2 [-0.7, +1.7] |
| 100 | 5 | 0.605 | 0.607 | 0.605 | 0.605 | 0.604 | 0.589 | pairwise_diverse 0.604 | +0.0 [-0.0, +2.6] |
| 100 | 8 | 0.671 | 0.672 | 0.670 | 0.670 | 0.669 | 0.657 | pairwise_diverse 0.666 | +0.5 [-0.0, +2.4] |
| 250 | 2 | 0.468 | 0.467 | 0.460 | 0.467 | 0.467 | 0.455 | greedy_coverage 0.462 | +0.6 [-0.8, +1.1] |
| 250 | 3 | 0.528 | 0.530 | 0.524 | 0.528 | 0.530 | 0.514 | turkmen_greedy_mi 0.545 | -1.7 [-2.4, -0.0] |
| 250 | 5 | 0.602 | 0.604 | 0.602 | 0.604 | 0.604 | 0.590 | turkmen_greedy_mi 0.603 | -0.0 [-0.6, +1.6] |
| 250 | 8 | 0.662 | 0.663 | 0.665 | 0.663 | 0.664 | 0.656 | turkmen_greedy_mi 0.668 | -0.6 [-1.4, +0.2] |
| 500 | 2 | 0.469 | 0.463 | 0.458 | 0.465 | 0.469 | 0.459 | saturate 0.468 | +0.1 [-0.7, +0.7] |
| 500 | 3 | 0.529 | 0.529 | 0.523 | 0.525 | 0.526 | 0.518 | turkmen_greedy_mi 0.542 | -1.3 [-2.6, -0.4] |
| 500 | 5 | 0.602 | 0.602 | 0.599 | 0.600 | 0.605 | 0.590 | turkmen_greedy_mi 0.599 | +0.3 [-0.8, +1.3] |
| 500 | 8 | 0.663 | 0.663 | 0.664 | 0.664 | 0.661 | 0.660 | turkmen_greedy_mi 0.665 | -0.2 [-1.2, +0.5] |
| 1000 | 2 | 0.471 | 0.465 | 0.464 | 0.465 | 0.472 | 0.459 | turkmen_greedy_mi 0.482 | -1.1 [-2.2, +0.0] |
| 1000 | 3 | 0.533 | 0.526 | 0.523 | 0.522 | 0.533 | 0.518 | turkmen_greedy_mi 0.540 | -0.7 [-2.1, -0.1] |
| 1000 | 5 | 0.599 | 0.596 | 0.595 | 0.597 | 0.600 | 0.591 | pairwise_diverse 0.599 | -0.0 [+0.4, +2.7] |
| 1000 | 8 | 0.657 | 0.655 | 0.655 | 0.655 | 0.658 | 0.661 | turkmen_greedy_mi 0.665 | -0.8 [-1.7, -0.1] |

### Table D-LRB (skewed). O4: KPES-3 minus KPES-2 worst-group cov, pp [CI]; share of replicates with identical selection

| n_cal | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|
| 50 | +0.5 [-0.1, +0.8]; same 90% | -0.0 [-0.4, +0.5]; same 80% | -0.3 [-0.6, +0.2]; same 78% | -0.1 [-0.3, +0.3]; same 80% |
| 100 | +0.5 [+0.0, +1.3]; same 70% | -0.4 [-0.8, +0.3]; same 68% | +0.2 [-0.2, +0.6]; same 74% | +0.0 [-0.3, +0.5]; same 72% |
| 250 | +0.0 [-0.9, +0.9]; same 52% | +0.2 [-0.5, +1.1]; same 56% | +0.2 [-0.3, +0.9]; same 46% | -0.1 [-0.4, +0.3]; same 62% |
| 500 | +0.4 [-0.5, +1.7]; same 32% | +0.5 [-0.4, +1.6]; same 26% | +0.2 [-0.7, +0.9]; same 38% | -0.0 [-0.4, +0.5]; same 44% |
| 1000 | -0.2 [-0.7, +0.9]; same 52% | -0.6 [-1.0, +0.4]; same 46% | -0.1 [-0.6, +0.8]; same 48% | +0.1 [-0.4, +0.6]; same 58% |

### Table E-LRB (skewed). Worst-group test coverage by method; last column KPES-2 minus best reference, pp [CI]

| n_cal | k | KPES-2 | KPES-3 | CP | τ=0 | shrink | top-k | best reference | KPES-2 − best ref |
|---|---|---|---|---|---|---|---|---|---|
| 50 | 2 | 0.454 | 0.458 | 0.455 | 0.455 | 0.455 | 0.448 | cmoa_truth_prediction 0.451 | +0.3 [-1.2, +1.3] |
| 50 | 3 | 0.522 | 0.522 | 0.524 | 0.523 | 0.528 | 0.513 | greedy_coverage 0.523 | -0.0 [-1.1, +0.8] |
| 50 | 5 | 0.604 | 0.601 | 0.603 | 0.602 | 0.603 | 0.590 | turkmen_greedy_mi 0.597 | +0.6 [-0.2, +2.2] |
| 50 | 8 | 0.671 | 0.670 | 0.671 | 0.671 | 0.671 | 0.660 | pairwise_diverse 0.661 | +1.1 [+0.8, +3.0] |
| 100 | 2 | 0.450 | 0.455 | 0.450 | 0.453 | 0.449 | 0.459 | cmoa_truth_prediction 0.460 | -1.1 [-2.4, -0.3] |
| 100 | 3 | 0.529 | 0.525 | 0.526 | 0.525 | 0.527 | 0.520 | turkmen_greedy_mi 0.531 | -0.2 [-1.1, +1.7] |
| 100 | 5 | 0.600 | 0.603 | 0.602 | 0.602 | 0.599 | 0.589 | turkmen_greedy_mi 0.598 | +0.2 [-0.4, +1.8] |
| 100 | 8 | 0.661 | 0.661 | 0.662 | 0.663 | 0.660 | 0.658 | pairwise_diverse 0.667 | -0.6 [-0.4, +1.4] |
| 250 | 2 | 0.464 | 0.464 | 0.464 | 0.461 | 0.463 | 0.455 | greedy_coverage 0.466 | -0.2 [-1.5, +0.6] |
| 250 | 3 | 0.525 | 0.527 | 0.528 | 0.526 | 0.524 | 0.517 | turkmen_greedy_mi 0.543 | -1.8 [-2.6, -0.1] |
| 250 | 5 | 0.599 | 0.600 | 0.601 | 0.601 | 0.599 | 0.589 | pairwise_diverse 0.603 | -0.4 [-0.4, +2.0] |
| 250 | 8 | 0.661 | 0.660 | 0.661 | 0.661 | 0.660 | 0.657 | turkmen_greedy_mi 0.669 | -0.8 [-1.7, -0.1] |
| 500 | 2 | 0.458 | 0.462 | 0.464 | 0.463 | 0.461 | 0.459 | greedy_coverage 0.464 | -0.5 [-2.0, +0.2] |
| 500 | 3 | 0.518 | 0.523 | 0.521 | 0.525 | 0.519 | 0.518 | turkmen_greedy_mi 0.541 | -2.2 [-3.5, -1.2] |
| 500 | 5 | 0.594 | 0.596 | 0.596 | 0.595 | 0.596 | 0.591 | pairwise_diverse 0.602 | -0.8 [-0.4, +2.1] |
| 500 | 8 | 0.665 | 0.665 | 0.664 | 0.665 | 0.666 | 0.656 | pairwise_diverse 0.666 | -0.1 [+0.0, +2.4] |
| 1000 | 2 | 0.466 | 0.464 | 0.462 | 0.463 | 0.467 | 0.456 | turkmen_greedy_mi 0.476 | -1.0 [-2.1, +0.2] |
| 1000 | 3 | 0.528 | 0.523 | 0.524 | 0.523 | 0.528 | 0.517 | turkmen_greedy_mi 0.541 | -1.3 [-2.3, -0.4] |
| 1000 | 5 | 0.598 | 0.598 | 0.597 | 0.597 | 0.597 | 0.590 | turkmen_greedy_mi 0.597 | +0.1 [-0.8, +1.1] |
| 1000 | 8 | 0.660 | 0.662 | 0.662 | 0.662 | 0.662 | 0.658 | turkmen_greedy_mi 0.665 | -0.5 [-1.3, +0.3] |


## Fix attempts for the negative O3/O4 results (added 2026-11-28, before ARIS round 1)

The user asked for this before anything was written off: try pooling or regularising the group estimates.
- `kpes2_discipline`: KPES-2 with the groups pooled into disciplines (4 MMLU categories; 5 LRB domains).
- `kpes2_blend`: worst-group joint failure + λ × mean pairwise error correlation. λ ∈ {0, 0.25, 1} is chosen by worst-group coverage on a 75/25 split *inside calibration*, then the selection is refit on all calibration questions.

Worst-group test coverage, E5 natural sampling (mean of 50 replicates); full-calibration results are in `e04_summary*.json`:

| bench | n_cal | k | KPES-2 | KPES-3 | KPES-2 discipline | KPES-2 blend | pairwise-diverse | greedy coverage | top-k |
|---|---|---|---|---|---|---|---|---|---|
| HELM | 50 | 3 | 0.625 | 0.624 | 0.620 | 0.630 | 0.648 | 0.615 | 0.612 |
| HELM | 50 | 5 | 0.674 | 0.672 | 0.667 | 0.715 | 0.728 | 0.662 | 0.645 |
| HELM | 50 | 8 | 0.731 | 0.731 | 0.724 | 0.771 | 0.778 | 0.683 | 0.668 |
| HELM | 100 | 3 | 0.628 | 0.630 | 0.623 | 0.618 | 0.675 | 0.623 | 0.604 |
| HELM | 100 | 5 | 0.695 | 0.691 | 0.694 | 0.701 | 0.746 | 0.673 | 0.630 |
| HELM | 100 | 8 | 0.726 | 0.724 | 0.728 | 0.766 | 0.797 | 0.696 | 0.654 |
| HELM | 250 | 3 | 0.643 | 0.640 | 0.636 | 0.645 | 0.696 | 0.624 | 0.603 |
| HELM | 250 | 5 | 0.701 | 0.702 | 0.701 | 0.708 | 0.773 | 0.688 | 0.625 |
| HELM | 250 | 8 | 0.755 | 0.752 | 0.747 | 0.773 | 0.806 | 0.723 | 0.637 |
| HELM | 1000 | 3 | 0.643 | 0.637 | 0.638 | 0.651 | 0.680 | 0.629 | 0.603 |
| HELM | 1000 | 5 | 0.736 | 0.733 | 0.717 | 0.736 | 0.766 | 0.715 | 0.630 |
| HELM | 1000 | 8 | 0.785 | 0.783 | 0.781 | 0.791 | 0.822 | 0.770 | 0.634 |
| LRB small | 50 | 3 | 0.521 | 0.517 | 0.514 | 0.524 | 0.523 | 0.523 | 0.517 |
| LRB small | 50 | 5 | 0.603 | 0.603 | 0.603 | 0.605 | 0.607 | 0.595 | 0.591 |
| LRB small | 50 | 8 | 0.669 | 0.669 | 0.671 | 0.665 | 0.666 | 0.654 | 0.657 |
| LRB small | 100 | 3 | 0.527 | 0.526 | 0.518 | 0.522 | 0.522 | 0.525 | 0.518 |
| LRB small | 100 | 5 | 0.605 | 0.607 | 0.604 | 0.604 | 0.604 | 0.598 | 0.589 |
| LRB small | 100 | 8 | 0.671 | 0.672 | 0.669 | 0.667 | 0.666 | 0.658 | 0.657 |
| LRB small | 250 | 3 | 0.528 | 0.530 | 0.525 | 0.528 | 0.524 | 0.521 | 0.514 |
| LRB small | 250 | 5 | 0.602 | 0.604 | 0.601 | 0.601 | 0.603 | 0.593 | 0.590 |
| LRB small | 250 | 8 | 0.662 | 0.663 | 0.662 | 0.660 | 0.666 | 0.660 | 0.656 |
| LRB small | 1000 | 3 | 0.533 | 0.526 | 0.531 | 0.529 | 0.523 | 0.525 | 0.518 |
| LRB small | 1000 | 5 | 0.599 | 0.596 | 0.600 | 0.599 | 0.599 | 0.595 | 0.591 |
| LRB small | 1000 | 8 | 0.657 | 0.655 | 0.662 | 0.661 | 0.665 | 0.656 | 0.661 |

**Reading.**
- Pooling into disciplines does not help: within ±1 pp of KPES-2. A discipline-level minimax still has to protect individual subjects it cannot see.
- Blending with pairwise diversity helps under scarce calibration on HELM: +4.1 pp at n_cal = 50, k = 5 (0.674 → 0.715), and +4.0 pp at n_cal = 50 / 100, k = 8. It still stays below plain pairwise-diverse, and λ tends to the top of the grid.
- So the pooled diversity statistic carries the generalisation, and the worst-group term adds nothing measurable on held-out subjects.
- At full calibration (E4), neither variant beats the strongest baseline by 2 pp on any bench, so O3 stays a fail.


## C3 evidence: worst-group instability and calibration–test gaps (`experiments/e04_optimism.py`, full calibration, 5 seeds)

This is a descriptive statistic, not a test. A calibration–test gap between two *minima* combines three things: selection effects, unequal group sizes, and a change in which group is the minimum. We therefore show three numbers:
- the calibration minimum;
- the test coverage of *that same* calibration-worst group;
- the test minimum, which is often a different group.

The blend uses the same inner validation split seed as in E4.

| bench | k | selector | cal worst | test cov. of the cal-worst group | test worst (any group) | cal − test worst | same worst group |
|---|---|---|---|---|---|---|---|
| HELM | 3 | topk_accuracy | 0.623 | 0.612 | 0.591 | +3.2 pp | 80% |
| HELM | 3 | greedy_coverage | 0.708 | 0.733 | 0.683 | +2.6 pp | 40% |
| HELM | 3 | pairwise_diverse | 0.726 | 0.739 | 0.695 | +3.1 pp | 60% |
| HELM | 3 | saturate | 0.761 | 0.758 | 0.655 | +10.6 pp | 40% |
| HELM | 3 | kpes2 | 0.778 | 0.812 | 0.657 | +12.1 pp | 0% |
| HELM | 3 | kpes2_blend | 0.771 | 0.812 | 0.647 | +12.3 pp | 0% |
| HELM | 5 | topk_accuracy | 0.633 | 0.630 | 0.629 | +0.4 pp | 80% |
| HELM | 5 | greedy_coverage | 0.765 | 0.782 | 0.780 | -1.5 pp | 80% |
| HELM | 5 | pairwise_diverse | 0.770 | 0.800 | 0.781 | -1.1 pp | 40% |
| HELM | 5 | saturate | 0.809 | 0.794 | 0.772 | +3.7 pp | 40% |
| HELM | 5 | kpes2 | 0.827 | 0.812 | 0.769 | +5.8 pp | 20% |
| HELM | 5 | kpes2_blend | 0.820 | 0.812 | 0.779 | +4.0 pp | 20% |
| HELM | 8 | topk_accuracy | 0.641 | 0.630 | 0.630 | +1.0 pp | 100% |
| HELM | 8 | greedy_coverage | 0.791 | 0.806 | 0.804 | -1.3 pp | 80% |
| HELM | 8 | pairwise_diverse | 0.805 | 0.830 | 0.822 | -1.8 pp | 80% |
| HELM | 8 | saturate | 0.835 | 0.824 | 0.811 | +2.4 pp | 60% |
| HELM | 8 | kpes2 | 0.853 | 0.806 | 0.791 | +6.2 pp | 60% |
| HELM | 8 | kpes2_blend | 0.851 | 0.812 | 0.795 | +5.6 pp | 40% |
| LRB small | 3 | topk_accuracy | 0.551 | 0.521 | 0.521 | +3.0 pp | 100% |
| LRB small | 3 | greedy_coverage | 0.544 | 0.511 | 0.511 | +3.3 pp | 100% |
| LRB small | 3 | pairwise_diverse | 0.524 | 0.522 | 0.522 | +0.2 pp | 100% |
| LRB small | 3 | saturate | 0.564 | 0.517 | 0.517 | +4.7 pp | 100% |
| LRB small | 3 | kpes2 | 0.582 | 0.572 | 0.529 | +5.2 pp | 80% |
| LRB small | 3 | kpes2_blend | 0.577 | 0.573 | 0.530 | +4.7 pp | 60% |
| LRB small | 5 | topk_accuracy | 0.612 | 0.594 | 0.594 | +1.8 pp | 100% |
| LRB small | 5 | greedy_coverage | 0.603 | 0.583 | 0.583 | +2.0 pp | 100% |
| LRB small | 5 | pairwise_diverse | 0.581 | 0.590 | 0.590 | -0.9 pp | 100% |
| LRB small | 5 | saturate | 0.640 | 0.591 | 0.591 | +4.8 pp | 100% |
| LRB small | 5 | kpes2 | 0.654 | 0.621 | 0.607 | +4.6 pp | 80% |
| LRB small | 5 | kpes2_blend | 0.650 | 0.613 | 0.613 | +3.7 pp | 100% |
| LRB small | 8 | topk_accuracy | 0.667 | 0.658 | 0.658 | +0.9 pp | 100% |
| LRB small | 8 | greedy_coverage | 0.675 | 0.655 | 0.655 | +2.0 pp | 100% |
| LRB small | 8 | pairwise_diverse | 0.665 | 0.668 | 0.662 | +0.3 pp | 80% |
| LRB small | 8 | saturate | 0.700 | 0.672 | 0.672 | +2.8 pp | 100% |
| LRB small | 8 | kpes2 | 0.709 | 0.676 | 0.676 | +3.3 pp | 100% |
| LRB small | 8 | kpes2_blend | 0.705 | 0.675 | 0.675 | +3.0 pp | 100% |

**Reading.**
- On HELM, the minimax selectors (KPES-2, its blend, Saturate) show the largest calibration–test gaps: +4.0 to +12.3 pp for KPES-2 and the blend. Pooled selectors show −1.8 to +3.1 pp.
- The calibration-worst subject is the test-worst subject in only 0–60% of seeds.
- The calibration-worst subject itself does **not** collapse on test. For KPES-2 at k = 3 it reaches 0.812, above its calibration value of 0.778. What happens instead is that a *different* subject becomes the minimum (0.657).
- So the evidence is **worst-group instability, with calibration–test gaps consistent with selection overfitting**: with 57 small groups, protecting the calibration-worst group does not protect whichever group is worst on test.
- On LRB (18 larger groups) the gaps are smaller (+3 to +5 pp) and the worst group is stable (80–100%).

## Shared-question bootstrap for the retained E2/E4/E5 contrasts (`experiments/shared_ci_e02_e05.py`, round-2 fix)

Earlier E2/E4/E5 intervals resampled each seed or replicate independently, although the same test questions recur across seeds and across E5's calibration draws. Below, the contrasts the paper keeps are recomputed from cached per-question indicators, with **one Poisson weight per question shared across all appearances**. This gives 1,000 resamples and percentile CIs, in pp. The E5 "replicate SE" and "fraction of replicates better" numbers in `e05_summary*.json` are **descriptive only**.

| bench | contrast | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|
| HELM | O2: best coverage − top-k, worst-group coverage | +2.3 [-2.3, +10.2] | +10.7 [+2.2, +15.8] | +15.1 [+5.5, +20.0] | +17.4 [+8.9, +22.9] |
| HELM | O2: same, overall vote accuracy | +0.0 [+0.0, +0.0] | -0.9 [-1.3, -0.4] | -2.0 [-2.5, -1.5] | -3.4 [-3.8, -2.8] |
| HELM | O3: KPES-2 − strongest baseline, worst cov | -6.3 [-12.1, +3.3] | -4.1 [-11.6, +4.2] | -1.1 [-9.4, +4.6] | -3.2 [-9.9, +2.3] |
| HELM | O3: KPES-2 − best of Turkmen/C-MoA/Saturate | -4.0 [-11.6, +6.0] | +0.2 [-7.7, +7.4] | -0.3 [-5.6, +4.8] | -2.0 [-5.8, +4.1] |
| HELM | O4 (natural, n_cal=50): KPES-3 − KPES-2 | -0.4 [-1.1, +0.2] | -0.1 [-0.8, +0.6] | -0.2 [-0.7, +0.3] | +0.0 [-0.4, +0.4] |
| HELM | E5 (natural, n_cal=50): KPES-2 − pairwise-diverse | +0.7 [-2.1, +2.8] | -2.3 [-5.8, +0.9] | -5.4 [-9.3, -1.2] | -4.7 [-9.2, -1.1] |
| HELM | E5 (natural, n_cal=50): blend − KPES-2 | +0.3 [-0.6, +1.2] | +0.5 [-1.5, +3.2] | +4.0 [+0.4, +7.6] | +4.0 [+0.5, +8.2] |
| HELM | O4 (natural, n_cal=100): KPES-3 − KPES-2 | -0.0 [-0.5, +0.4] | +0.2 [-0.3, +0.9] | -0.4 [-0.7, +0.5] | -0.2 [-0.6, +0.4] |
| HELM | E5 (natural, n_cal=100): KPES-2 − pairwise-diverse | -1.0 [-4.8, +2.1] | -4.7 [-8.1, +0.3] | -5.1 [-8.0, -1.2] | -7.1 [-11.2, -2.9] |
| HELM | E5 (natural, n_cal=100): blend − KPES-2 | -0.3 [-0.8, +0.4] | -1.0 [-2.4, +0.6] | +0.6 [-1.4, +3.3] | +4.0 [+0.7, +7.5] |
| HELM | O4 (natural, n_cal=250): KPES-3 − KPES-2 | +0.3 [-0.9, +1.3] | -0.2 [-0.9, +1.1] | +0.1 [-1.2, +1.3] | -0.3 [-0.9, +1.1] |
| HELM | E5 (natural, n_cal=250): KPES-2 − pairwise-diverse | -4.0 [-9.0, +0.4] | -5.3 [-8.4, -0.1] | -7.1 [-9.3, -2.8] | -5.1 [-7.9, -2.1] |
| HELM | E5 (natural, n_cal=250): blend − KPES-2 | -0.1 [-0.8, +0.5] | +0.2 [-0.9, +0.9] | +0.7 [-0.6, +1.9] | +1.7 [-0.2, +3.9] |
| LRB small | O2: best coverage − top-k, worst-group coverage | +0.0 [+0.0, +0.0] | -0.7 [-3.6, +2.3] | -1.2 [-4.4, +1.7] | +0.1 [-2.0, +1.7] |
| LRB small | O2: same, overall vote accuracy | +0.0 [+0.0, +0.0] | +0.4 [-0.1, +1.0] | -0.6 [-1.1, -0.1] | -0.6 [-1.0, -0.3] |
| LRB small | O3: KPES-2 − strongest baseline, worst cov | -0.3 [-5.7, +2.9] | -1.2 [-9.0, +1.4] | +0.9 [-3.7, +2.7] | +0.4 [-2.1, +3.9] |
| LRB small | O3: KPES-2 − best of Turkmen/C-MoA/Saturate | -0.3 [-5.7, +2.9] | -1.2 [-9.0, +1.4] | +1.6 [-2.1, +3.9] | +0.4 [-2.1, +3.9] |
| LRB small | O4 (natural, n_cal=50): KPES-3 − KPES-2 | -0.1 [-0.4, +0.2] | -0.4 [-0.6, +0.4] | +0.0 [-0.3, +0.5] | -0.0 [-0.2, +0.2] |
| LRB small | E5 (natural, n_cal=50): KPES-2 − pairwise-diverse | +0.3 [-1.1, +1.3] | -0.3 [-1.1, +1.9] | -0.5 [-1.4, +2.7] | +0.3 [-0.8, +3.6] |
| LRB small | E5 (natural, n_cal=50): blend − KPES-2 | -0.0 [-0.3, +0.3] | +0.3 [-0.4, +1.1] | +0.2 [-1.6, +1.3] | -0.4 [-3.5, +1.0] |
| LRB small | O4 (natural, n_cal=100): KPES-3 − KPES-2 | -0.0 [-0.5, +0.5] | -0.2 [-0.7, +0.4] | +0.2 [-0.8, +0.5] | +0.1 [-0.4, +0.4] |
| LRB small | E5 (natural, n_cal=100): KPES-2 − pairwise-diverse | -0.1 [-1.2, +1.3] | +0.5 [-0.7, +3.1] | +0.0 [-1.0, +4.8] | +0.5 [-0.9, +4.1] |
| LRB small | E5 (natural, n_cal=100): blend − KPES-2 | +0.3 [-0.3, +0.6] | -0.5 [-0.9, +0.0] | -0.1 [-1.3, +0.6] | -0.4 [-2.4, +1.0] |
| LRB small | O4 (natural, n_cal=250): KPES-3 − KPES-2 | -0.1 [-0.5, +0.6] | +0.2 [-0.4, +1.0] | +0.1 [-0.4, +0.6] | +0.1 [-0.2, +0.5] |
| LRB small | E5 (natural, n_cal=250): KPES-2 − pairwise-diverse | +0.7 [-1.4, +2.2] | +0.4 [-1.1, +3.0] | -0.0 [-1.0, +4.7] | -0.4 [-1.5, +4.0] |
| LRB small | E5 (natural, n_cal=250): blend − KPES-2 | -0.4 [-1.0, +0.0] | +0.0 [-0.4, +0.5] | -0.2 [-0.7, +0.4] | -0.2 [-1.2, +0.2] |
| LRB flagship | O2: best coverage − top-k, worst-group coverage | -6.3 [-8.0, -4.6] | +0.0 [+0.0, +0.0] | +0.6 [-0.3, +1.4] | +0.5 [-0.2, +1.3] |
| LRB flagship | O2: same, overall vote accuracy | +0.0 [-0.0, +0.0] | +0.0 [+0.0, +0.0] | -0.8 [-1.3, -0.4] | -0.0 [-0.3, +0.3] |
| LRB flagship | O3: KPES-2 − strongest baseline, worst cov | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -0.0 [-0.6, +0.6] |
| LRB flagship | O3: KPES-2 − best of Turkmen/C-MoA/Saturate | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |

**The verdicts are unchanged with shared weights.**
- O2 passes on HELM at k ≥ 3: the lower CI bounds are +2.2, +5.5 and +8.9 pp. It fails on both LRB pools.
- O3 fails everywhere.
- O4 fails everywhere.
- On HELM under scarce calibration, pairwise-diverse beats KPES-2 with CIs below 0 at n_cal ≤ 250 for k ≥ 3.
- The blend's gain over KPES-2 (+4.0 pp at n_cal = 50 / 100, k = 8) has a CI above 0. It still does not reach pairwise-diverse.

## Held-out groups (`experiments/e04_heldout_groups.py`; added while waiting for ARIS round 3)

Groups are split into 5 folds. Selection uses all questions of 4 folds, and each held-out group is scored once, when its fold is held out. This is averaged over 5 random fold assignments; the sd is across assignments. The analysis is descriptive, with no bootstrap.

| bench | k | top-k | greedy coverage | pairwise-diverse | Turkmen MI | Saturate | KPES-2 |
|---|---|---|---|---|---|---|---|
| HELM (57 subjects) | 3 | 0.620 | 0.723 | 0.729 | 0.657 | 0.689 | 0.724 |
| HELM (57 subjects) | 5 | 0.633 | 0.767 | 0.771 | 0.758 | 0.751 | 0.772 |
| HELM (57 subjects) | 8 | 0.639 | 0.788 | 0.807 | 0.767 | 0.792 | 0.808 |
| LRB small (18 datasets) | 3 | 0.542 | 0.534 | 0.521 | 0.552 | 0.532 | 0.537 |
| LRB small (18 datasets) | 5 | 0.607 | 0.597 | 0.588 | 0.605 | 0.598 | 0.598 |
| LRB small (18 datasets) | 8 | 0.669 | 0.668 | 0.667 | 0.676 | 0.665 | 0.661 |

**Reading** (worst held-out-group oracle coverage).
- On HELM the O2 pattern holds for subjects never seen during selection: greedy coverage and pairwise-diverse beat top-k by 10–17 pp.
- KPES-2 shows similar observed coverage to the pooled selectors on held-out subjects (descriptive) (k = 3 / 5 / 8: 0.724 / 0.772 / 0.808, vs pairwise-diverse 0.729 / 0.771 / 0.807).
- So the minimax objective is not *worse* at protecting unseen subjects; it is simply no better, and it costs voted accuracy: 0.814 vs 0.840 for pairwise-diverse at k = 8.
- On LRB, with whole datasets held out, all selectors are within about ±2 pp.

## What this means for the paper (honest reading)

1. **Supported:**
   - *Accuracy-based selection hides poor worst-subject coverage on a heterogeneous pool.* On HELM, top-k loses 11–17 pp worst-group coverage at k ≥ 3.
   - *Coverage and voted accuracy trade off.* Coverage gains are lost at the vote, which is the suppression story.
   - *E1:* pairwise max-ent over-predicts joint failure, one-factor IRT under-predicts it, and no subject shows excess beyond both.
2. **Not supported:**
   - KPES-2/3 as a better selector. They lose to a plain pairwise-diversity baseline under scarce calibration and tie with Saturate, Turkmen and C-MoA at full calibration.
   - The uncertainty adjustment (KPES-3) as a source of gains.
3. **On LLMRouterBench:** the pool is homogeneous (20 open 7–9B models, accuracies 0.34–0.71) and the groups are whole datasets. Selection choices barely matter there (±2 pp), so it does not replicate O2 either.
4. **Options (for the author to decide; nothing here was tuned to pass):**
   - (a) Reframe as an evaluation or diagnostic paper. Its findings would be: worst-group coverage vs accuracy, the coverage–vote gap (suppression), why minimax selection overfits small groups, and the E1 bracket.
   - (b) Keep a method, but make it pooled rather than minimax, e.g. pairwise-diversity regularised toward group coverage. Pre-register it and test it on a third benchmark.
   - (c) Move the method effort to aggregation (KPES-4), since the vote, not coverage, is the bottleneck.

## Reproduce

```bash
python experiments/e01b_followup.py --part r1
```
```bash
python experiments/e02_e04_selection.py            # add --bench llmrouterbench for R5
```
```bash
python experiments/e05_ncal.py --reps 10 --workers 16   # add --bench llmrouterbench for R5
```
LLMRouterBench comes from `python -I scripts/fetch_data.py llmrouterbench`, extracted into `data/raw/llmrouterbench/extract/` (JSON only). Arena-hard and other graded datasets are excluded rather than binarised.
