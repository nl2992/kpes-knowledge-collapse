# E74 to E77 results (ARIS round 4 P0 package, cached outputs, protocol e74_protocol.md)

Scripts: `experiments/e74_action_table.py`, `e74_analysis.py`, `e75_calibration_size.py`, `e76_nested_ladder.py`, `e77_regime_baselines.py`. Outputs: `e74_action_table.json`, `e74_analysis.json`, `e75_calibration_size.json`, `e76_nested_ladder.json`, `e77_regime_baselines.json`. All intervals are 95% percentile bootstraps clustered by benchmark, k and split seed (scenarios share questions across pools, so intervals are optimistic).

## E74-8 corrected tournament (900 scenarios, calibration-only tie-breaks)
Mean test accuracy (percent): calibration-accuracy selection 79.99, always expand 79.52, diagnosis rule v2 79.47, always weighted aggregation 79.12, random action 78.65, status quo 77.86, best initial-pool single model 77.73, oracle 80.11.
- v2 minus calibration-accuracy selection: -0.52 pp [-0.68, -0.38]. Regret reduction against calibration-accuracy selection: -447% (v2 regret 0.64 pp, calibration-accuracy 0.12 pp).
- v2 minus strongest fixed policy (always expand): -0.05 pp [-0.28, +0.15].
- v2 minus status quo: +1.61 pp [+1.35, +1.88]. v2 minus the best initial-pool single model (the calibration-best model inside the initial half-pool, not the best full-pool model): +1.74 pp [+1.44, +2.04].
- Criterion (regret reduction of at least 20% with a positive interval, or at least +1 pp over the strongest matched-cost comparator) not met. v2 beats the status quo and the single-model baseline and ties the best fixed policy.
- v2 never chooses expansion on HELM, LRB small and CulturalBench and always chooses it on LRB flagship, so on these data the rule acts as a benchmark-level switch.

## E74-11 cost frontier
Calibration cost counted as member outputs scored on the calibration split. v2 costs 195,480 member outputs per scenario on average against 383,518 for calibration-accuracy selection (49% lower), because it scores the expanded pool only when it expands. Measured CPU for the diagnosis is 0.0019 s against 0.029 s for evaluating four candidate policies.
- HELM: 50.6% cost saving at -0.29 pp [-0.42, -0.18]. LRB small: 50.0% saving at -0.43 pp [-0.53, -0.34]. CulturalBench: 50.0% saving at -1.55 pp. LRB flagship: no saving (expands every time), -0.14 pp.
- Lenient criterion (within 0.5 pp at a measured saving of at least 10% in one pool) met on HELM, with LRB small at the margin (point estimate inside, lower bound -0.53). Strict criterion (within 0.5 pp at 25% lower cost in two pools) met for point estimates on HELM and LRB small only. The pooled difference of -0.52 pp lies slightly outside the margin. The saving comes from never expanding on three benchmarks, which a benchmark-level default would reproduce.

## E74-9 incremental value of the diagnosis (gradient-boosted action policies, capability set C against C plus stage shares D)
- Leave one benchmark out: HELM C+D has 14% higher regret than C only (interval -22% to -8% reduction, so harm), LRB small and flagship give identical choices in every arm, CulturalBench +2% [-7%, +11%].
- Seeds 0 to 14 to seeds 20 to 24: C+D regret reduction -13% [-33%, +1%] against C only. Shuffled D is as good as real D (-2.5% [-18%, +11%]) and benchmark identity alone is on par.
- Criterion (at least 10% lower regret with a positive interval in two held-out settings) not met. Lenient criterion (positive incremental value in one setting, no clear pooled harm) not met. The stage shares carry no detectable incremental value over capability features for choosing an action.

## E74-10 stage-to-action map (Spearman correlation of stage share with the gain of its matched action, six benchmark and k cells)
- Suppression share to weighted-aggregation gain: positive with an interval above zero in 4 of 6 cells (rho .25 to .67), no negative cell.
- Pool-absence share to expansion gain: positive in 1 of 6 (LRB flagship, .27) and negative in 4 of 6 (-.21 to -.47).
- Selection-omission share to coverage-selection gain: positive in 0 of 6, negative in 3 of 6.
- One of three prespecified relationships replicates, so the lenient criterion is met and the main criterion (two relationships plus positive policy value of D) is not.

## E75 calibration-sample-size reliability (test seeds 20 to 24, 10 subsample draws per scenario, reference rates from the held-out half)
- At 500 labels the median absolute error of the three stage rates is 0.4 to 1.4 pp in all six cells (HELM 0.35/0.81/0.80 and 0.35/0.69/0.80, LRB small 1.10/0.85/1.04 and 0.98/0.57/1.11, LRB flagship 1.37/0.66/0.95, CulturalBench 0.87/0.64/1.30). At 100 labels errors are 0.8 to 2.9 pp.
- Dominant-stage identification where the true top-two gap is at least 3 pp: at 500 labels 99% (HELM k=5), 90% and 88% (LRB small k=3, 5), 100% (LRB flagship), 99% (CulturalBench). At 100 labels 66% to 100%. HELM k=3 has no scenario with a 3 pp gap.
- Criterion (median error at most 2 pp and dominant-stage accuracy at least 80% at 500 labels in three benchmarks) met in all four benchmarks. LRB flagship is stable at every size because pool absence leads there in every scenario.

## E76 nested information-set ladder (E31 inner and outer language folds, 6,546 pairs, 20.3-point headroom)
Net gain over plurality, percent of items [95% CI], and difference from the E31 stacker rule: I0 1.34 [0.57, 2.02], -0.03 [-0.19, 0.13]. I1 1.35, -0.02. I2 1.17, -0.20. I3 1.24, -0.13. I4 1.26, -0.11 [-0.53, 0.34]. I4 with a boosted gate 1.02, -0.35 [-0.96, 0.29]. Stacker 1.37 [0.63, 2.06]. Headroom captured 5.0% to 6.8%.
- With first-stage features generated out of fold as in E31, no richer information set exceeds the stacker. Criterion (at least 1 pp over the strongest same-information baseline, or 15% of headroom, positive interval) not met, lenient criterion not met. The E72 conclusion is unchanged and now holds under the nested construction.

## E77 regime-model baselines (33,035 E68 ensembles, leave one benchmark out, MAE of retention)
- HELM: regime model .0230 against best baseline .0232 (0.7% lower). LRB flagship: .0221 against .0223 (0.7% lower). LRB small: .0390 against .0276 (42% higher). CulturalBench: .0463 against .0395 from a boosted regressor (17% higher).
- Criterion (at least 10% lower MAE than the strongest baseline in three of four holdouts) not met, lenient criterion (5% in two) not met. The regime model matches but does not beat stronger capability baselines on unseen benchmarks.

## E77 denominator stress (question-matched LRB, 12-model pools, rates as percent of all questions)
- Small pool: pool absence 19.3 / 19.2 / 19.3, selection omission 3.7 / 1.4 / 0.3 and suppression 7.1 / 9.2 / 10.6 for k = 3 / 5 / 8. Pool absence leads by 12.2, 10.0 and 8.7 pp.
- Flagship pool: pool absence 7.3, selection omission 1.8 / 1.3 / 0.6 and suppression 4.0 / 4.6 / 5.4. Pool absence leads by 3.2, 2.6 and 1.8 pp.
- Pool absence dominates in both pools at every k, with a lead above 3 pp in the small pool at every k and in the flagship pool at k = 3 only. Only one stage regime (pool absence dominant) persists, so the criterion of two regimes with a 3 pp gap is not met. Suppression grows with k in both pools (7.1 to 10.6 and 4.0 to 5.4 percent of questions).

## What these results mean for the paper
1. The diagnosis can be estimated reliably from about 500 labelled calibration items (E75), a positive result.
2. The diagnosis locates which stage loses answers. It does not by itself identify which intervention helps: the stage shares showed no reliable incremental benefit over capability features under the evaluated estimators for choosing an action (E74-9), only the suppression-to-aggregation relationship replicates (E74-10), and pool absence points to expansion only in one pool.
3. The cost advantage of the rule is real (about half of the calibration outputs) but is reproduced by a benchmark-level default and costs 0.5 pp against calibration-accuracy selection.
4. The nested information ladder (E76) removes the nesting caveat on E72 and confirms its null result.
5. The regime model does not beat stronger capability baselines on unseen benchmarks (E77).

## Addendum after ARIS round 5 (E75b, E78 and scope notes)
- Cost wording. The 49% figure is a count of calibration member responses required under the stated acquisition model (the expanded pool is scored only when the rule expands). It is not measured generation, labelling or monetary cost, and the CPU timings exclude accuracy computation and the fitting of the chosen aggregator.
- Protocol deviations. The feature table includes `base_cal_acc`, which is outside the capability set listed in the protocol; E78 repeats the incremental-value test without it. E75 used 10 draws, not 20; E75b uses 20 draws.
- E75b (selection on one half of the calibration split, stages estimated on a disjoint sample of the other half, 20 draws, benchmark-default baseline). At 500 labels the median stage-rate error is 0.3 to 1.4 pp (0.8 to 1.3 pp at 250 for CulturalBench, whose separated diagnosis half is under 500 items). Dominant-stage accuracy among scenarios with a true gap of at least 3 pp is .98 (HELM k=5), .82 and .91 (LRB small k=3, 5), 1.0 (LRB flagship) and .97 at 250 (CulturalBench). A retrospective default (the modal held-out dominant stage of each benchmark and size, so it uses held-out outcomes) is correct in 100% of those scenarios in every cell. Only three scenarios of LRB small k=3 (60 draws) and none on HELM k=3 have a gap of 3 pp, so the comparison is thin. HELM k=3 has no scenario with a gap of 3 pp, and LRB small k=3 has 60 of 1,000 eligible draws; its unconditional accuracy is .59 at 500 labels against .72 for the default.
- E78 (protocol capability set, no `base_cal_acc`, LRB holdouts trained without the other LRB pool, shuffled shares generated inside each partition). Regret reduction of capability plus shares over capability alone: HELM +3.9% [-3.8%, +11.4%], CulturalBench -0.7% [-2.0%, +0.5%], later seeds +0.6% [-19.1%, +14.6%], both LRB holdouts 0% (identical choices). The null result of E74-9 holds under question-disjoint training and partition-local shuffles.

## E79 dependence-aware uncertainty and E80 collision counterfactual (protocol e80_protocol.md; scripts e79_question_bootstrap.py, e80_collision_counterfactual.py, e76_nested_ladder.py with language-cluster bootstrap)
E79. Per-question correctness was stored for all 900 E74 scenarios (observed means reproduce the table). Questions, and separately the split groups (subjects or datasets), were resampled within each benchmark, so scenarios that share questions move together. Policy choices stay fixed, so the intervals condition on the observed pool draws and calibration splits.
- Diagnosis rule minus calibration-accuracy selection: -0.52 pp, question bootstrap [-0.65, -0.38], group bootstrap [-0.76, -0.29].
- Minus always expand: -0.05 pp, [-0.22, +0.16] by question and [-0.86, +1.30] by group (includes zero).
- Minus status quo: +1.61 pp, [+1.48, +1.74] by question and [+0.88, +2.69] by group. Minus best initial-pool single model: +1.74 pp, [+1.61, +1.91] and [+1.21, +2.47].
- Per benchmark against calibration-accuracy selection (group intervals): HELM -0.29 [-0.46, -0.13], LRB small -0.43 [-0.99, -0.05], LRB flagship -0.14 [-0.64, +0.22], CulturalBench -1.55 [-2.56, -0.60].
- Every sign survives and the four pooled comparisons keep their interval classification. The frontier-pool deficit against calibration-accuracy selection becomes inconclusive (earlier [-0.21, -0.06], question bootstrap [-0.32, +0.04], group bootstrap [-0.64, +0.22]). Pooled group intervals are 1.6 to 5 times wider than the earlier cluster bootstrap. The intervals still condition on the fitted policies, pool draws and calibration splits, and the two LRB benchmarks were resampled independently although they share questions.
E76 language-cluster bootstrap (30 languages, each replicate divided by the items of the resampled languages, corrected after ARIS round 6). Stacker 1.37 [0.67, 2.09], I4 1.26 [0.45, 2.05]. Differences from the thresholded E31 stacker rule stay between -0.93 and +0.33 with every interval including zero. The null result is unchanged.
E80. Four-option multiple-choice questions only (HELM 2,431 of about 7,000 test questions per scenario because questions with an unparseable member answer are excluded, LRB small 1,541, LRB flagship 784, CulturalBench 245). Correctness is kept and each wrong valid answer is redrawn uniformly among the three wrong options.
- Suppression falls by 0.73 pp (HELM k=3), 1.29 (HELM k=5), 1.18 (LRB small k=3), 2.24 (LRB small k=5), 1.08 (LRB flagship k=3) and 2.24 (CulturalBench k=3), which is 15% to 26% of the actual suppression (4.1 to 11.0 pp). Intervals over the five seeds are narrow except CulturalBench [1.55, 3.06].
- The permutation control (wrong answers shuffled among members inside a question) moves suppression by at most 0.05 pp.
- ARIS round 6 found the first E80 version invalid for the LRB pools (their codes are response strings, not options, and negative codes passed the filter). The text below describes the corrected rerun on HELM MMLU and CulturalBench only (questions where every pool member gave a parsed answer, valid gold). Suppression falls by 0.73 and 1.29 pp (HELM k=3, 5) and 2.25 pp (CulturalBench), 18% to 26% of its level; the permutation control moves it by at most 0.01 pp. The 2 pp criterion is met in one of three cells and the lenient 1 pp criterion in two. Independent uniform redraws retain some collisions, so the result is a sensitivity bound, not the share of suppression caused by collisions. The counterfactual assumes uniform wrong options and excludes questions with unparseable answers, so it is diagnostic, not causal.

## E81 challenger-generation versus gate headroom (cached INCLUDE logits, E31 outer language folds, protocol thresholds 10% and 25% set before running)
The chosen-challenger oracle gains 20.30 points of items (the E31 headroom). An oracle that may use any of the three selected members' answers gains 24.18, so choosing one challenger excludes 16.0% of the recovery opportunities (language-cluster interval 13.4% to 18.7%, item interval 14.6% to 17.8%). The share is neither below 10% nor above 25%. The identification bottleneck is not explained away by challenger construction alone, and challenger construction is not negligible either, so the result is reported descriptively.
