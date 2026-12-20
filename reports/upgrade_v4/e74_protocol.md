# E74 to E77 protocol, ARIS round 4 P0 package on cached outputs (frozen 2026-12-20, before any new number was inspected)

All four experiments reuse cached member outputs. No model calls. Criteria below are fixed now. Missed criteria are reported as measured.

## E74 corrected action-outcome table (ARIS items 8, 9, 10, 11)

Scenarios. The 900 E69 scenarios (benchmarks HELM MMLU, LRB small, LRB flagship, CulturalBench; k as in E69; split seeds 0 to 4, 10 to 14, 20 to 24; ten initial-pool draws each), regenerated with the calibration-only tie-break. For every scenario the table stores the test accuracy of four actions (expand, coverage selection, weighted aggregation, joint), the status quo and the best single model, plus calibration-only features, measured CPU time and the number of member outputs each policy needs on the calibration split.

Calibration-only features. Capability set C: mean and maximum calibration accuracy of the initial pool, mean accuracy of the selected ensemble, accuracy spread of the selected ensemble, mean pairwise error correlation of the selected ensemble (dependence), ensemble size k, initial-pool size, full-pool size, benchmark identity. Diagnosis set D: the three stage shares (pool absence, selection omission, suppression) of the base ensemble error.

E74-8 tournament. Policies: diagnosis rule v2 (threshold 0.50), calibration-accuracy selection, each fixed action, status quo, strongest single model, random action, oracle (upper bound only). Success: regret reduction of at least 20% against calibration-accuracy selection with a positive interval, or at least +1 pp over the strongest matched-cost comparator. Lenient: non-inferiority within 0.5 pp with a measured calibration-cost saving.

E74-9 incremental value. Learned policy: one gradient-boosted regressor (depth 2, 150 trees, learning rate 0.05) per action predicting test gain over the status quo; the policy picks the action with the largest prediction. Arms: C only, C plus D, C plus shuffled D (shuffled within benchmark, 5 shuffles averaged), benchmark-only. Held-out settings: leave one benchmark out (four settings) and train on seeds 0 to 14 then test on seeds 20 to 24. Success: C plus D has at least 10% lower regret than C only with a positive paired interval in at least two held-out settings. Lenient: positive incremental value in one setting with no clear pooled harm.

E74-10 stage-action map. Prespecified relationships: pool-absence share predicts expansion gain; suppression share predicts weighted-aggregation gain; selection-omission share predicts coverage gain. Measured by Spearman correlation inside each benchmark and k cell, with the number of cells in which the sign is positive and the confidence interval excludes zero. Success: at least two of the three relationships replicate in at least half of the cells, and the learned policy gain of D over C is positive. Lenient: one relationship replicates. Contradictory mappings are retained.

E74-11 cost frontier. Cost of a policy equals the number of member outputs evaluated on the calibration split (the dominant cost), plus measured process CPU seconds. Success: diagnosis rule within 0.5 pp of calibration-accuracy selection at at least 25% lower calibration cost in two benchmarks. Lenient: at least 10% lower in one benchmark.

## E75 calibration-sample-size reliability (ARIS item 7)

For each benchmark and k, pools as in E74. Calibration subsamples of 50, 100, 250, 500 and 1,000 items (and the full calibration half) are drawn 20 times per scenario. Stage rates are estimated on the subsample and compared with the rates measured on the held-out half for the same ensemble. Metrics: median absolute error of each stage rate; dominant-stage identification accuracy among scenarios whose true top two stages differ by at least 3 pp of questions. Success: median error at most 2 pp and dominant-stage accuracy at least 80% at 500 items in three benchmarks. Lenient: at most 4 pp and 70%.

## E76 nested information-set ladder (ARIS item 15)

Reuses E31 construction exactly (outer five language folds, inner four-fold out-of-fold pair features for the gate training part, gate threshold chosen on the inner pairs). Feature sets I0 to I4 as in E72 with logistic gates, plus one gradient-boosted gate on I4. Baseline: E31 stacker rule. Metrics: net gain over plurality as percent of items, share of the 20.3-point headroom captured, paired item bootstrap against the stacker. Success: at least 1 pp over the strongest same-information baseline or at least 15% of headroom, with a positive interval. Lenient: at least 0.5 pp and at least 10% of headroom.

## E77 stronger regime baselines and denominator stress (ARIS items 2 and 5)

Rebuild the E68 ensembles (same seeds). Predict retention with (a) the E68 regime model, (b) accuracy-only, (c) linear with mean, maximum and spread of accuracy, k, dependence, family diversity, (d) a gradient-boosted regressor on the same features, with equal tuning budget (fixed hyperparameters, none tuned on the test benchmark). Leave one benchmark out. Success: the regime model has at least 10% lower MAE than the strongest baseline in three of four holdouts. Lenient: at least 5% in two holdouts. Denominator stress: dominant-stage shares recomputed for k = 3, 5, 8 on question-matched LRB small and flagship ensembles, reported as fractions of all questions and of errors; success is that at least two stage regimes persist with a dominant-stage gap above 3 pp.
