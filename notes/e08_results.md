> **Superseded 2026-12-04 (flagship rows).** The LRB-flagship numbers below include SimpleQA, whose records hold the grader verdict, not an answer. Corrected values: see README.md, `reports/external_audit_2026-12-04.md` and `experiments/e08_summary_llmrouterbench_flagship.json` (suppression share 39% at k=8; plurality .634 vs best single .665; no majority-suppression claim for the flagship pool).

# E8 (KPES-4) results: unavailability vs suppression, and aggregation (updated after ARIS round 1, 2026-11-28)

Numbers come from `experiments/e08_summary{,_llmrouterbench,_llmrouterbench_flagship,_llmrouterbench_shared4,_llmrouterbench_flagship_shared4}.json`, produced by `experiments/e08_aggregation.py`. The protocol matches E2–E5:
- 80/20 split stratified by group, seeds 0–4, k ∈ {2, 3, 5, 8}.
- Everything is fit on calibration only, with fixed hyperparameters (γ = 5, τ = 20, L2 = 1).

**Changes made in response to ARIS round 1**
1. **References.** Two k-independent references now sit beside top-k + plurality:
   - **best single model**, the most accurate model on calibration;
   - **pool routing**, which sends each question to the calibration-best model of its group among *all* models.
   Two aggregators were added: **subject-specific exp(γ·acc) weighting** (DFPE-style) and **group routing within the ensemble**.
2. **Answer coding.** LRB answers are now full, case-sensitive strings. Before, they were lowercased and cut at 500 characters, which merged distinct outputs: on HumanEval, 110/164 questions had distinct outputs merged. An aggregate answer is scored by its **representative**, the best-calibrated member of S that gave exactly that answer, so cached scores are never transferred between models. Identical outputs with inconsistent cached scores are rare: 8 of 27,685 answer clusters in the small pool and 16 of 16,973 in the flagship pool.
3. **Statistics.**
   - All intervals use **one Poisson bootstrap weight per test question, shared across the 5 seeds**, because test sets overlap. That gives 1,000 resamples and percentile CIs; percentile CIs on min statistics are somewhat biased.
   - Inference is reported for a **fixed list of named contrasts**.
   - The "best combination per k" table is chosen on test and labelled **exploratory**.
   - O6 is a maximum over 20 candidates per k, so treat it as descriptive.
4. **Suppression types.** Each plurality-suppressed question is classified as:
   - *outvoted*: a wrong answer beats all correct members together;
   - *fragmented*: correct members together match or outnumber the winner but are split across distinct strings;
   - *tie lost*.
   These are reported by answer format. A **shared-dataset sensitivity** run restricts both LRB pools to the same four datasets (aime, gpqa, livecodebench, livemathbench).

## Headline (honest reading)

| | HELM | LRB small | LRB flagship |
|---|---|---|---|
| top-k + plurality accuracy (k = 3 / 5 / 8) | 0.881 / 0.884 / 0.887 | 0.720 / 0.722 / 0.728 | 0.606 / 0.567 / 0.539 |
| best single model / pool routing | 0.874 / 0.879 | 0.714 / 0.740 | 0.590 / 0.614 |
| suppression share of top-k + plurality error (k = 3 / 5 / 8) | 41 / 55 / 63% | 37 / 48 / 58% | 36 / 47 / 54% |

1. **Suppression is large everywhere and grows with k.** It is a majority of ensemble error at k = 8 on all three benches, and on HELM already at k = 5. At k = 5 on both LRB pools it is about 47–48%, just below half.
2. **On HELM, aggregation does not help.** At k ≥ 3 the named contrasts gain at most about 0.3 pp overall (top-k + subject competence). Worst-group differences stay inside ±3 pp, with CIs covering 0. The exploratory best-by-test combinations reach +0.66 pp (k = 2) and +0.43 pp (k = 8). Coverage-selected ensembles with any aggregator stay 0.5–1.4 pp below top-k + plurality overall.
3. **On LRB, the gains mostly undo the damage plurality does.** Plurality over k frontier models is *worse than the best single model* on the flagship pool: 0.539 vs 0.590 at k = 8. Competence-aware aggregation recovers this and more:
   - **Overall accuracy beats the best single model.**
     - Small pool, greedy coverage + subject competence at k = 8: +4.0 pp [+3.3, +4.6].
     - Flagship, pairwise-diverse + stacked logistic at k = 8: +6.0 pp [+5.2, +6.9].
   - **Worst-group accuracy does not beat the best single model or pool routing.** Small pool: +0.0 to +2.3 pp, with CIs covering 0. The reviewer was right: the worst-group "gains" over top-k + plurality are recovered plurality damage, not better protection of the worst group.
   - **The flagship stacker trades the worst group for overall accuracy.** Pairwise-diverse + stacked logistic at k = 8 gains +6.0 pp overall over the best single model but *loses* 1.8 pp [−3.2, −0.2] on the worst group. Competence weighting on the flagship pool exactly matches the best single model on the worst group.
4. **The HELM-vs-LRB difference is not one clean cause.**
   - **Shared-dataset sensitivity.** We restricted both LRB pools to the 4 datasets they share (aime, gpqa, livecodebench, livemathbench). The restriction is applied *before* splitting, selecting and fitting, so it changes both the evaluation mix and the fitted pipeline. On the restriction, the named methods show **no detectable advantage over top-k + plurality** (small pool: −0.6 to −0.1 pp; flagship: −3.2 to +0.2 pp). **Some gains over the best single model remain**: small-pool competence weighting gives +2.4 pp [+1.0, +3.9]; flagship competence weighting gives +0.8 to +1.0 pp. The overall gains are therefore sensitive to dataset composition. This experiment does not attribute them to specific datasets.
   - **Suppression types differ by answer format.**
     - Multiple-choice (all of HELM; MC datasets in LRB): 74–95% of suppressed answers are *outvoted* by a shared wrong letter.
     - Code: most suppression is a *lost tie* (62–100% at k = 3), because every program is a distinct string. At k = 8 a further 36–46% is *fragmented* correct support (small pool).
     - Math: mostly lost ties at k = 3.
     - Open text (flagship): mostly outvoted (80–90%).
   - So "competence heterogeneity across groups" is a supported but not isolated explanation. The plausible mechanisms are:
     - domain-dependent competence, which competence weighting exploits;
     - answer fragmentation and ties on free-form tasks;
     - shared wrong answers on multiple-choice tasks, which no weighting rule can recover once the wrong majority is well calibrated.

## HELM MMLU (79 models, 57 subjects)

### Named contrasts vs top-k + plurality (fixed list; shared-question bootstrap, 95% percentile CI, pp)

| k | contrast | acc | worst | Δ overall | Δ worst-group | Δ worst-5 | Δ overall vs best single | Δ worst vs best single | Δ worst vs pool routing |
|---|---|---|---|---|---|---|---|---|---|
| 2 | *reference: top-k + plurality* | 0.874 | 0.505 | | | | | | |
| 2 | *best single* / *pool routing* | 0.874 / 0.879 | 0.505 / 0.506 | | | | | | |
| 2 | greedy_coverage+subject_competence | 0.879 | 0.508 | +0.5 [+0.1, +0.9] | +0.3 [-6.7, +8.0] | +2.5 [-0.5, +5.3] | +0.5 [+0.1, +0.9] | +0.3 [-6.7, +8.0] | +0.2 [-5.4, +6.3] |
| 2 | greedy_coverage+subject_exp_weighted | 0.879 | 0.508 | +0.5 [+0.1, +0.9] | +0.3 [-6.7, +8.0] | +2.5 [-0.5, +5.3] | +0.5 [+0.1, +0.9] | +0.3 [-6.7, +8.0] | +0.2 [-5.4, +6.3] |
| 2 | greedy_coverage+group_routing | 0.879 | 0.508 | +0.5 [+0.1, +0.9] | +0.3 [-6.7, +8.0] | +2.5 [-0.5, +5.3] | +0.5 [+0.1, +0.9] | +0.3 [-6.7, +8.0] | +0.2 [-5.4, +6.3] |
| 2 | pairwise_diverse+stacked_logistic | 0.874 | 0.505 | -0.0 [-0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -0.1 [-8.3, +7.5] |
| 2 | topk_accuracy+subject_competence | 0.875 | 0.492 | +0.0 [-0.3, +0.3] | -1.3 [-3.0, +2.0] | -0.1 [-1.4, +1.4] | +0.1 [-0.2, +0.4] | -1.3 [-3.0, +2.0] | -1.4 [-8.7, +6.9] |
| 2 | topk_accuracy+stacked_logistic | 0.874 | 0.505 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -0.1 [-8.3, +7.5] |
| 3 | *reference: top-k + plurality* | 0.881 | 0.509 | | | | | | |
| 3 | *best single* / *pool routing* | 0.874 / 0.879 | 0.505 / 0.506 | | | | | | |
| 3 | greedy_coverage+subject_competence | 0.879 | 0.518 | -0.2 [-0.6, +0.2] | +0.9 [-5.5, +7.8] | +1.5 [-2.2, +3.8] | +0.5 [+0.1, +0.9] | +1.3 [-6.3, +8.0] | +1.2 [-5.6, +6.7] |
| 3 | greedy_coverage+subject_exp_weighted | 0.879 | 0.528 | -0.2 [-0.6, +0.2] | +1.9 [-4.8, +8.2] | +1.9 [-1.8, +4.0] | +0.5 [+0.1, +0.9] | +2.3 [-5.0, +8.1] | +2.2 [-5.3, +7.6] |
| 3 | greedy_coverage+group_routing | 0.879 | 0.508 | -0.2 [-0.7, +0.2] | -0.1 [-6.3, +7.2] | +1.2 [-2.4, +3.6] | +0.5 [+0.1, +0.9] | +0.3 [-7.3, +7.4] | +0.2 [-6.1, +6.0] |
| 3 | pairwise_diverse+stacked_logistic | 0.874 | 0.505 | -0.7 [-1.0, -0.4] | -0.4 [-4.3, +4.7] | -1.4 [-3.6, +0.4] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -0.1 [-8.5, +7.5] |
| 3 | topk_accuracy+subject_competence | 0.884 | 0.524 | +0.3 [+0.1, +0.4] | +1.5 [+0.0, +4.0] | +0.6 [-0.1, +1.7] | +1.0 [+0.6, +1.3] | +1.9 [-3.9, +5.9] | +1.8 [-7.9, +8.0] |
| 3 | topk_accuracy+stacked_logistic | 0.883 | 0.524 | +0.2 [+0.0, +0.4] | +1.5 [-0.2, +4.0] | +0.5 [-0.5, +1.8] | +0.9 [+0.6, +1.2] | +1.9 [-4.0, +5.9] | +1.8 [-7.9, +8.1] |
| 5 | *reference: top-k + plurality* | 0.884 | 0.550 | | | | | | |
| 5 | *best single* / *pool routing* | 0.874 / 0.879 | 0.505 / 0.506 | | | | | | |
| 5 | greedy_coverage+subject_competence | 0.879 | 0.521 | -0.5 [-0.9, -0.1] | -2.9 [-7.2, +5.5] | +0.4 [-3.0, +2.7] | +0.5 [+0.0, +0.9] | +1.6 [-5.5, +8.5] | +1.5 [-4.8, +7.6] |
| 5 | greedy_coverage+subject_exp_weighted | 0.877 | 0.501 | -0.6 [-1.1, -0.2] | -4.9 [-8.9, +4.3] | -0.3 [-3.8, +2.2] | +0.3 [-0.2, +0.8] | -0.4 [-6.2, +6.0] | -0.5 [-7.1, +6.7] |
| 5 | greedy_coverage+group_routing | 0.879 | 0.508 | -0.5 [-0.9, -0.0] | -4.2 [-8.2, +4.5] | -0.4 [-3.8, +2.0] | +0.5 [+0.1, +0.9] | +0.3 [-7.0, +7.8] | +0.2 [-5.5, +6.6] |
| 5 | pairwise_diverse+stacked_logistic | 0.874 | 0.505 | -1.0 [-1.4, -0.5] | -4.5 [-7.9, +2.6] | -2.9 [-5.6, -0.7] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -0.1 [-8.3, +8.4] |
| 5 | topk_accuracy+subject_competence | 0.887 | 0.544 | +0.3 [+0.1, +0.4] | -0.6 [-3.8, +4.6] | +0.9 [-0.8, +3.0] | +1.2 [+0.8, +1.7] | +3.9 [-3.9, +9.4] | +3.8 [-4.6, +9.1] |
| 5 | topk_accuracy+stacked_logistic | 0.885 | 0.545 | +0.1 [-0.1, +0.3] | -0.5 [-3.1, +4.2] | +0.1 [-1.6, +2.2] | +1.1 [+0.6, +1.6] | +4.0 [-3.5, +9.0] | +3.9 [-5.1, +9.3] |
| 8 | *reference: top-k + plurality* | 0.887 | 0.551 | | | | | | |
| 8 | *best single* / *pool routing* | 0.874 / 0.879 | 0.505 / 0.506 | | | | | | |
| 8 | greedy_coverage+subject_competence | 0.878 | 0.540 | -0.8 [-1.3, -0.4] | -1.0 [-6.2, +4.9] | +0.4 [-2.9, +2.3] | +0.4 [-0.1, +0.9] | +3.5 [-3.8, +7.8] | +3.4 [-4.9, +8.4] |
| 8 | greedy_coverage+subject_exp_weighted | 0.879 | 0.524 | -0.8 [-1.2, -0.3] | -2.6 [-6.5, +5.7] | +0.7 [-2.9, +2.6] | +0.5 [-0.0, +1.0] | +1.9 [-3.3, +7.7] | +1.8 [-5.1, +8.5] |
| 8 | greedy_coverage+group_routing | 0.878 | 0.508 | -0.8 [-1.3, -0.4] | -4.2 [-9.9, +5.4] | +0.3 [-3.8, +2.6] | +0.4 [-0.0, +0.8] | +0.3 [-6.9, +7.5] | +0.2 [-5.9, +6.1] |
| 8 | pairwise_diverse+stacked_logistic | 0.873 | 0.515 | -1.4 [-1.8, -0.9] | -3.5 [-10.1, +2.8] | -2.7 [-6.4, -0.5] | -0.1 [-0.5, +0.2] | +1.0 [-4.9, +3.4] | +0.9 [-9.3, +7.5] |
| 8 | topk_accuracy+subject_competence | 0.889 | 0.525 | +0.2 [+0.0, +0.4] | -2.6 [-5.6, +1.7] | +0.4 [-1.5, +1.5] | +1.4 [+1.0, +1.9] | +1.9 [-5.3, +7.2] | +1.8 [-6.5, +8.1] |
| 8 | topk_accuracy+stacked_logistic | 0.888 | 0.549 | +0.1 [-0.1, +0.4] | -0.2 [-3.8, +5.0] | +1.6 [-0.9, +2.8] | +1.4 [+0.9, +1.9] | +4.3 [-2.4, +9.0] | +4.3 [-4.1, +9.3] |

### Suppression types under plurality (share of suppressed questions: outvoted / fragmented correct support / lost tie)

| k | selector | overall | by format |
|---|---|---|---|
| 3 | topk_accuracy | 87 / 0 / 13 | multiple_choice: 87/0/13 (n=677) |
| 3 | greedy_coverage | 65 / 0 / 35 | multiple_choice: 65/0/35 (n=950) |
| 3 | pairwise_diverse | 78 / 0 / 22 | multiple_choice: 78/0/22 (n=2051) |
| 3 | kpes2 | 63 / 0 / 37 | multiple_choice: 63/0/37 (n=1697) |
| 8 | topk_accuracy | 84 / 0 / 16 | multiple_choice: 84/0/16 (n=1004) |
| 8 | greedy_coverage | 93 / 0 / 7 | multiple_choice: 93/0/7 (n=1760) |
| 8 | pairwise_diverse | 91 / 0 / 9 | multiple_choice: 91/0/9 (n=1975) |
| 8 | kpes2 | 91 / 0 / 9 | multiple_choice: 91/0/9 (n=2386) |

### Decomposition with plurality (pp): accuracy gap top-k − selector = Δ unavailable + Δ suppressed; suppression share of top-k error

| k | top-k suppression share | greedy_coverage: gap / ΔU / ΔS | pairwise_diverse: gap / ΔU / ΔS | kpes2: gap / ΔU / ΔS |
|---|---|---|---|---|
| 2 | 18.2% | +0.0 / -2.3 / +2.3 | +0.0 / -1.2 / +1.2 | +0.4 / -0.8 / +1.2 |
| 3 | 40.6% | +0.9 / -1.0 / +1.9 | +9.2 / -0.6 / +9.8 | +8.2 / +0.9 / +7.3 |
| 5 | 55.5% | +2.0 / -1.8 / +3.8 | +11.1 / -1.5 / +12.6 | +7.7 / -0.1 / +7.8 |
| 8 | 63.2% | +3.4 / -2.0 / +5.4 | +4.8 / -2.2 / +6.9 | +8.4 / -1.4 / +9.8 |

### O6 (coverage/diversity selector + aggregator; 18 candidates per k; passes listed)

| k | selector + aggregator | recovered | Δ worst-group | Δ overall | passes with CI |
|---|---|---|---|---|---|
| 2 | greedy_coverage + dawid_skene | 43% | +2.4 [-4.0, +4.8] | -0.2 [-0.6, +0.2] | no |
| 2 | greedy_coverage + discipline_competence | 36% | +0.3 [-6.8, +8.2] | +0.7 [+0.3, +1.0] | no |
| 2 | greedy_coverage + group_routing | 41% | +0.3 [-6.7, +8.0] | +0.5 [+0.1, +0.9] | no |
| 2 | greedy_coverage + stacked_discipline | 36% | +0.3 [-6.8, +8.2] | +0.7 [+0.3, +1.0] | no |
| 2 | greedy_coverage + subject_competence | 41% | +0.3 [-6.7, +8.0] | +0.5 [+0.1, +0.9] | no |
| 2 | greedy_coverage + subject_exp_weighted | 41% | +0.3 [-6.7, +8.0] | +0.5 [+0.1, +0.9] | no |
| 3 | greedy_coverage + dawid_skene | 22% | +0.6 [-4.0, +5.8] | -0.8 [-1.3, -0.4] | no |
| 3 | greedy_coverage + dependence_adjusted | 20% | +1.3 [-4.0, +4.5] | -0.6 [-1.0, -0.3] | no |
| 3 | greedy_coverage + discipline_competence | 32% | +0.9 [-5.7, +7.4] | -0.1 [-0.5, +0.3] | no |
| 3 | greedy_coverage + stacked_discipline | 33% | +0.9 [-5.7, +7.4] | -0.1 [-0.6, +0.3] | no |
| 3 | greedy_coverage + stacked_logistic | 20% | +1.3 [-4.0, +4.5] | -0.6 [-1.0, -0.3] | no |
| 3 | greedy_coverage + subject_competence | 34% | +0.9 [-5.5, +7.8] | -0.2 [-0.6, +0.2] | no |
| 3 | greedy_coverage + subject_exp_weighted | 30% | +1.9 [-4.8, +8.2] | -0.2 [-0.6, +0.2] | no |
| 5 | none | | | | |
| 8 | none | | | | |

### Exploratory: best combination per k (selected on test)

| k | best | acc | Δ overall | Δ worst |
|---|---|---|---|---|
| 2 | greedy_coverage + discipline_competence | 0.881 | +0.7 [+0.3, +1.0] | +0.3 [-6.8, +8.2] |
| 3 | topk_accuracy + stacked_discipline | 0.884 | +0.3 [-0.1, +0.6] | +0.5 [-4.7, +8.0] |
| 5 | topk_accuracy + stacked_discipline | 0.887 | +0.3 [+0.1, +0.6] | +0.5 [-2.4, +7.2] |
| 8 | topk_accuracy + stacked_discipline | 0.891 | +0.4 [+0.1, +0.7] | +0.8 [-3.1, +6.8] |

## LLMRouterBench small pool (20 open 7–9B models, 18 datasets)

### Named contrasts vs top-k + plurality (fixed list; shared-question bootstrap, 95% percentile CI, pp)

| k | contrast | acc | worst | Δ overall | Δ worst-group | Δ worst-5 | Δ overall vs best single | Δ worst vs best single | Δ worst vs pool routing |
|---|---|---|---|---|---|---|---|---|---|
| 2 | *reference: top-k + plurality* | 0.718 | 0.370 | | | | | | |
| 2 | *best single* / *pool routing* | 0.714 / 0.740 | 0.370 / 0.364 | | | | | | |
| 2 | greedy_coverage+subject_competence | 0.724 | 0.370 | +0.5 [+0.0, +1.0] | +0.0 [+0.0, +0.6] | +0.3 [-0.8, +1.5] | +1.0 [+0.5, +1.5] | +0.0 [+0.0, +1.8] | +0.6 [-2.8, +3.9] |
| 2 | greedy_coverage+subject_exp_weighted | 0.723 | 0.360 | +0.5 [-0.0, +1.0] | -1.0 [-3.6, +1.7] | +0.1 [-1.1, +1.5] | +0.9 [+0.4, +1.4] | -1.0 [-3.6, +1.9] | -0.4 [-3.1, +2.2] |
| 2 | greedy_coverage+group_routing | 0.723 | 0.360 | +0.5 [-0.0, +1.0] | -1.0 [-3.6, +1.7] | +0.1 [-1.1, +1.5] | +0.9 [+0.4, +1.4] | -1.0 [-3.6, +1.9] | -0.4 [-3.1, +2.2] |
| 2 | pairwise_diverse+stacked_logistic | 0.714 | 0.370 | -0.4 [-0.5, -0.2] | +0.0 [-1.4, +0.0] | -0.4 [-1.3, -0.0] | +0.0 [+0.0, +0.1] | +0.0 [+0.0, +0.0] | +0.6 [-2.9, +3.8] |
| 2 | topk_accuracy+subject_competence | 0.724 | 0.370 | +0.5 [+0.0, +1.0] | +0.0 [+0.0, +0.6] | +0.3 [-0.8, +1.5] | +1.0 [+0.5, +1.5] | +0.0 [+0.0, +1.8] | +0.6 [-2.8, +3.9] |
| 2 | topk_accuracy+stacked_logistic | 0.718 | 0.370 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.4 [+0.3, +0.6] | +0.0 [+0.0, +1.4] | +0.6 [-2.8, +3.8] |
| 3 | *reference: top-k + plurality* | 0.720 | 0.368 | | | | | | |
| 3 | *best single* / *pool routing* | 0.714 / 0.740 | 0.370 / 0.364 | | | | | | |
| 3 | greedy_coverage+subject_competence | 0.738 | 0.370 | +1.9 [+1.3, +2.5] | +0.1 [-1.3, +8.4] | +9.3 [+5.9, +11.1] | +2.5 [+1.8, +3.1] | +0.0 [+0.0, +2.0] | +0.6 [-3.1, +3.9] |
| 3 | greedy_coverage+subject_exp_weighted | 0.739 | 0.381 | +2.0 [+1.4, +2.6] | +1.3 [+0.1, +9.4] | +9.6 [+6.4, +11.6] | +2.5 [+1.9, +3.3] | +1.2 [-1.7, +4.2] | +1.7 [-1.4, +4.6] |
| 3 | greedy_coverage+group_routing | 0.739 | 0.360 | +1.9 [+1.3, +2.5] | -0.9 [-2.2, +7.4] | +9.1 [+5.8, +11.0] | +2.5 [+1.8, +3.2] | -1.0 [-3.4, +2.0] | -0.4 [-3.0, +2.3] |
| 3 | pairwise_diverse+stacked_logistic | 0.716 | 0.370 | -0.3 [-0.9, +0.2] | +0.1 [-1.5, +8.2] | +5.7 [+2.7, +7.2] | +0.2 [+0.1, +0.4] | +0.0 [+0.0, +0.2] | +0.6 [-3.4, +3.8] |
| 3 | topk_accuracy+subject_competence | 0.733 | 0.370 | +1.4 [+0.9, +1.9] | +0.1 [-1.3, +8.2] | +6.7 [+4.0, +8.2] | +1.9 [+1.5, +2.5] | +0.0 [+0.0, +1.5] | +0.6 [-3.1, +3.9] |
| 3 | topk_accuracy+stacked_logistic | 0.720 | 0.368 | +0.1 [-0.0, +0.2] | +0.0 [+0.0, +0.0] | -0.0 [-0.4, +0.0] | +0.6 [+0.1, +1.2] | -0.1 [-8.2, +1.5] | +0.4 [-8.0, +2.0] |
| 5 | *reference: top-k + plurality* | 0.722 | 0.317 | | | | | | |
| 5 | *best single* / *pool routing* | 0.714 / 0.740 | 0.370 / 0.364 | | | | | | |
| 5 | greedy_coverage+subject_competence | 0.746 | 0.370 | +2.4 [+1.8, +3.0] | +5.3 [+0.8, +15.3] | +12.4 [+8.8, +14.1] | +3.2 [+2.6, +3.8] | +0.0 [+0.0, +1.7] | +0.6 [-2.8, +4.4] |
| 5 | greedy_coverage+subject_exp_weighted | 0.747 | 0.393 | +2.5 [+1.9, +3.0] | +7.6 [+3.4, +17.1] | +12.7 [+9.4, +14.5] | +3.3 [+2.6, +4.0] | +2.3 [-0.7, +5.7] | +2.9 [-0.3, +6.0] |
| 5 | greedy_coverage+group_routing | 0.738 | 0.360 | +1.6 [+0.9, +2.2] | +4.2 [+0.4, +13.9] | +10.9 [+7.5, +12.7] | +2.4 [+1.8, +3.0] | -1.0 [-3.4, +1.9] | -0.4 [-2.9, +2.3] |
| 5 | pairwise_diverse+stacked_logistic | 0.716 | 0.370 | -0.6 [-1.3, +0.0] | +5.3 [+0.6, +15.1] | +7.8 [+4.5, +9.2] | +0.2 [+0.1, +0.3] | +0.0 [+0.0, +0.0] | +0.6 [-3.1, +4.1] |
| 5 | topk_accuracy+subject_competence | 0.743 | 0.370 | +2.1 [+1.6, +2.6] | +5.3 [+0.8, +14.2] | +9.1 [+6.7, +10.9] | +2.9 [+2.3, +3.5] | +0.0 [-2.4, +1.3] | +0.6 [-3.5, +4.3] |
| 5 | topk_accuracy+stacked_logistic | 0.726 | 0.367 | +0.4 [+0.0, +0.8] | +5.0 [+1.0, +10.1] | +3.2 [+1.8, +4.6] | +1.3 [+0.7, +1.9] | -0.3 [-8.5, +1.9] | +0.3 [-8.0, +2.5] |
| 8 | *reference: top-k + plurality* | 0.728 | 0.279 | | | | | | |
| 8 | *best single* / *pool routing* | 0.714 / 0.740 | 0.370 / 0.364 | | | | | | |
| 8 | greedy_coverage+subject_competence | 0.754 | 0.370 | +2.5 [+2.0, +3.1] | +9.1 [+3.8, +18.4] | +12.8 [+9.7, +14.5] | +4.0 [+3.3, +4.6] | +0.0 [-0.8, +1.4] | +0.6 [-3.0, +3.9] |
| 8 | greedy_coverage+subject_exp_weighted | 0.747 | 0.390 | +1.9 [+1.4, +2.4] | +11.1 [+5.9, +19.4] | +10.6 [+8.0, +12.7] | +3.4 [+2.7, +4.0] | +2.0 [-2.0, +4.8] | +2.6 [-1.4, +5.0] |
| 8 | greedy_coverage+group_routing | 0.738 | 0.358 | +1.0 [+0.3, +1.7] | +7.9 [+2.9, +17.5] | +11.5 [+8.1, +13.5] | +2.4 [+1.7, +3.1] | -1.2 [-3.4, +1.5] | -0.6 [-2.7, +1.7] |
| 8 | pairwise_diverse+stacked_logistic | 0.723 | 0.381 | -0.6 [-1.2, +0.1] | +10.3 [+4.9, +19.3] | +9.4 [+6.0, +10.8] | +0.9 [+0.6, +1.2] | +1.2 [-0.4, +2.9] | +1.7 [-2.0, +4.9] |
| 8 | topk_accuracy+subject_competence | 0.747 | 0.370 | +1.9 [+1.4, +2.4] | +9.1 [+3.6, +17.7] | +10.5 [+7.8, +12.6] | +3.3 [+2.6, +4.0] | +0.0 [-2.7, +1.1] | +0.6 [-3.7, +3.7] |
| 8 | topk_accuracy+stacked_logistic | 0.728 | 0.351 | -0.1 [-0.5, +0.4] | +7.2 [+1.8, +11.1] | +2.1 [+0.3, +3.8] | +1.4 [+0.8, +2.0] | -1.9 [-11.6, +0.8] | -1.3 [-11.7, +1.4] |

### Suppression types under plurality (share of suppressed questions: outvoted / fragmented correct support / lost tie)

| k | selector | overall | by format |
|---|---|---|---|
| 3 | topk_accuracy | 60 / 0 / 40 | code: 63/0/37 (n=412); label: 51/0/49 (n=586); math: 40/0/60 (n=62); multiple_choice: 75/0/25 (n=378) |
| 3 | greedy_coverage | 51 / 0 / 49 | code: 38/0/62 (n=341); label: 44/0/56 (n=630); math: 29/0/71 (n=75); multiple_choice: 74/0/26 (n=446) |
| 3 | pairwise_diverse | 50 / 0 / 50 | code: 11/0/89 (n=289); label: 50/0/50 (n=523); math: 24/0/76 (n=72); multiple_choice: 76/0/24 (n=527) |
| 3 | kpes2 | 49 / 0 / 51 | code: 19/0/81 (n=365); label: 52/0/48 (n=548); math: 21/0/79 (n=126); multiple_choice: 74/0/26 (n=519) |
| 8 | topk_accuracy | 68 / 13 / 19 | code: 42/36/22 (n=721); label: 78/2/20 (n=810); math: 60/15/26 (n=129); multiple_choice: 90/0/10 (n=557) |
| 8 | greedy_coverage | 64 / 16 / 20 | code: 35/43/22 (n=739); label: 70/4/25 (n=867); math: 57/20/23 (n=132); multiple_choice: 89/0/11 (n=637) |
| 8 | pairwise_diverse | 67 / 13 / 19 | code: 35/46/19 (n=585); label: 75/3/22 (n=937); math: 53/15/32 (n=145); multiple_choice: 88/0/12 (n=673) |
| 8 | kpes2 | 63 / 15 / 22 | code: 30/45/25 (n=708); label: 69/5/26 (n=997); math: 47/15/37 (n=177); multiple_choice: 91/0/9 (n=755) |

### Decomposition with plurality (pp): accuracy gap top-k − selector = Δ unavailable + Δ suppressed; suppression share of top-k error

| k | top-k suppression share | greedy_coverage: gap / ΔU / ΔS | pairwise_diverse: gap / ΔU / ΔS | kpes2: gap / ΔU / ΔS |
|---|---|---|---|---|
| 2 | 25.1% | +0.0 / +0.0 / +0.0 | +0.4 / +2.2 / -1.8 | +3.5 / +3.0 / +0.6 |
| 3 | 36.5% | -0.3 / -0.7 / +0.4 | +2.2 / +2.4 / -0.2 | +3.4 / +2.5 / +0.9 |
| 5 | 47.7% | +0.6 / -0.9 / +1.5 | +3.0 / +3.2 / -0.2 | +2.9 / +1.0 / +1.9 |
| 8 | 58.2% | +0.7 / -0.4 / +1.1 | +2.9 / +2.1 / +0.9 | +3.7 / +0.7 / +3.0 |

### O6 (coverage/diversity selector + aggregator; 18 candidates per k; passes listed)

| k | selector + aggregator | recovered | Δ worst-group | Δ overall | passes with CI |
|---|---|---|---|---|---|
| 2 | none | | | | |
| 3 | greedy_coverage + dependence_adjusted | 14% | +0.1 [-1.3, +8.2] | -0.1 [-0.7, +0.4] | no |
| 3 | greedy_coverage + subject_competence | 43% | +0.1 [-1.3, +8.4] | +1.9 [+1.3, +2.5] | no |
| 3 | greedy_coverage + subject_exp_weighted | 35% | +1.3 [+0.1, +9.4] | +2.0 [+1.4, +2.6] | yes |
| 3 | pairwise_diverse + acc_weighted | 31% | +0.1 [-1.5, +8.2] | -0.3 [-0.9, +0.3] | no |
| 3 | pairwise_diverse + dawid_skene | 31% | +0.1 [-1.5, +8.2] | -0.3 [-0.9, +0.3] | no |
| 3 | pairwise_diverse + dependence_adjusted | 31% | +0.1 [-1.5, +8.2] | -0.3 [-0.9, +0.3] | no |
| 3 | pairwise_diverse + discipline_competence | 31% | +0.1 [-1.5, +8.2] | -0.3 [-0.9, +0.3] | no |
| 3 | pairwise_diverse + group_routing | 45% | +0.1 [-1.5, +8.2] | +0.3 [-0.3, +0.8] | no |
| 3 | pairwise_diverse + stacked_discipline | 46% | +0.1 [-1.6, +8.1] | +0.1 [-0.5, +0.7] | no |
| 3 | pairwise_diverse + stacked_logistic | 31% | +0.1 [-1.5, +8.2] | -0.3 [-0.9, +0.2] | no |
| 3 | pairwise_diverse + subject_competence | 45% | +0.1 [-1.5, +8.2] | +0.3 [-0.3, +0.8] | no |
| 5 | greedy_coverage + dependence_adjusted | 22% | +5.1 [+0.7, +13.9] | -0.0 [-0.6, +0.5] | yes |
| 5 | greedy_coverage + discipline_competence | 24% | +5.3 [+0.8, +15.1] | +0.6 [+0.0, +1.2] | yes |
| 5 | greedy_coverage + group_routing | 42% | +4.2 [+0.4, +13.9] | +1.6 [+0.9, +2.2] | yes |
| 5 | greedy_coverage + stacked_discipline | 20% | +6.4 [+1.7, +13.5] | +0.1 [-0.4, +0.6] | yes |
| 5 | greedy_coverage + stacked_logistic | 11% | +1.5 [-1.3, +7.1] | -0.6 [-1.0, -0.1] | no |
| 5 | greedy_coverage + subject_competence | 34% | +5.3 [+0.8, +15.3] | +2.4 [+1.8, +3.0] | yes |
| 5 | greedy_coverage + subject_exp_weighted | 29% | +7.6 [+3.4, +17.1] | +2.5 [+1.9, +3.0] | yes |
| 5 | pairwise_diverse + acc_weighted | 33% | +5.3 [+0.6, +15.1] | -0.6 [-1.2, +0.1] | no |
| 5 | pairwise_diverse + dawid_skene | 30% | +5.4 [+0.8, +15.1] | -0.9 [-1.5, -0.2] | no |
| 5 | pairwise_diverse + dependence_adjusted | 33% | +5.3 [+0.6, +15.1] | -0.6 [-1.2, +0.1] | no |
| 5 | pairwise_diverse + discipline_competence | 33% | +5.3 [+0.6, +15.1] | -0.6 [-1.3, +0.1] | no |
| 5 | pairwise_diverse + group_routing | 38% | +5.3 [+0.6, +15.1] | +0.0 [-0.6, +0.7] | yes |
| 5 | pairwise_diverse + stacked_discipline | 37% | +5.3 [+0.6, +15.1] | -0.4 [-1.0, +0.2] | no |
| 5 | pairwise_diverse + stacked_logistic | 33% | +5.3 [+0.6, +15.1] | -0.6 [-1.3, +0.0] | no |
| 5 | pairwise_diverse + subject_competence | 36% | +5.3 [+0.6, +14.9] | -0.2 [-0.8, +0.5] | yes |
| 5 | pairwise_diverse + subject_exp_weighted | 31% | +2.7 [-2.0, +12.0] | -0.5 [-1.1, +0.2] | no |
| 8 | greedy_coverage + dependence_adjusted | 15% | +8.5 [+3.0, +13.6] | -0.4 [-0.9, +0.1] | yes |
| 8 | greedy_coverage + discipline_competence | 23% | +9.1 [+3.9, +17.5] | +0.7 [+0.2, +1.2] | yes |
| 8 | greedy_coverage + group_routing | 38% | +7.9 [+2.9, +17.5] | +1.0 [+0.3, +1.7] | yes |
| 8 | greedy_coverage + stacked_discipline | 20% | +9.5 [+4.2, +14.6] | -0.4 [-0.9, +0.2] | yes |
| 8 | greedy_coverage + stacked_logistic | 17% | +7.8 [+2.8, +13.6] | -0.4 [-0.9, +0.1] | yes |
| 8 | greedy_coverage + subject_competence | 30% | +9.1 [+3.8, +18.4] | +2.5 [+2.0, +3.1] | yes |
| 8 | greedy_coverage + subject_exp_weighted | 22% | +11.1 [+5.9, +19.4] | +1.9 [+1.4, +2.4] | yes |
| 8 | pairwise_diverse + dependence_adjusted | 33% | +9.1 [+3.9, +18.6] | -1.0 [-1.6, -0.3] | no |
| 8 | pairwise_diverse + discipline_competence | 32% | +9.1 [+3.9, +18.6] | -0.3 [-1.0, +0.4] | yes |
| 8 | pairwise_diverse + group_routing | 37% | +9.1 [+3.9, +18.5] | -0.3 [-0.9, +0.4] | yes |
| 8 | pairwise_diverse + stacked_discipline | 33% | +10.3 [+5.0, +18.7] | -0.5 [-1.1, +0.2] | no |
| 8 | pairwise_diverse + stacked_logistic | 34% | +10.3 [+4.9, +19.3] | -0.6 [-1.2, +0.1] | no |
| 8 | pairwise_diverse + subject_competence | 33% | +9.1 [+3.9, +18.3] | -0.3 [-0.9, +0.4] | yes |
| 8 | pairwise_diverse + subject_exp_weighted | 21% | +10.5 [+5.1, +18.4] | -0.7 [-1.3, -0.1] | no |

### Exploratory: best combination per k (selected on test)

| k | best | acc | Δ overall | Δ worst |
|---|---|---|---|---|
| 2 | greedy_coverage + subject_competence | 0.724 | +0.5 [+0.0, +1.0] | +0.0 [+0.0, +0.6] |
| 3 | greedy_coverage + subject_exp_weighted | 0.739 | +2.0 [+1.4, +2.6] | +1.3 [+0.1, +9.4] |
| 5 | greedy_coverage + subject_exp_weighted | 0.747 | +2.5 [+1.9, +3.0] | +7.6 [+3.4, +17.1] |
| 8 | greedy_coverage + subject_competence | 0.754 | +2.5 [+2.0, +3.1] | +9.1 [+3.8, +18.4] |

## LLMRouterBench flagship pool (12 frontier models, 8 datasets)

### Named contrasts vs top-k + plurality (fixed list; shared-question bootstrap, 95% percentile CI, pp)

| k | contrast | acc | worst | Δ overall | Δ worst-group | Δ worst-5 | Δ overall vs best single | Δ worst vs best single | Δ worst vs pool routing |
|---|---|---|---|---|---|---|---|---|---|
| 2 | *reference: top-k + plurality* | 0.590 | 0.268 | | | | | | |
| 2 | *best single* / *pool routing* | 0.590 / 0.614 | 0.268 / 0.268 | | | | | | |
| 2 | greedy_coverage+subject_competence | 0.616 | 0.268 | +2.6 [+1.7, +3.5] | +0.0 [+0.0, +0.0] | +1.5 [+1.0, +2.2] | +2.6 [+1.7, +3.6] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 2 | greedy_coverage+subject_exp_weighted | 0.616 | 0.268 | +2.6 [+1.7, +3.5] | +0.0 [+0.0, +0.0] | +1.5 [+1.0, +2.2] | +2.6 [+1.7, +3.6] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 2 | greedy_coverage+group_routing | 0.616 | 0.268 | +2.6 [+1.7, +3.5] | +0.0 [+0.0, +0.0] | +1.5 [+1.0, +2.2] | +2.6 [+1.7, +3.6] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 2 | pairwise_diverse+stacked_logistic | 0.590 | 0.268 | +0.0 [-0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.2 [+0.0, +0.7] | +0.1 [+0.0, +0.1] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 2 | topk_accuracy+subject_competence | 0.616 | 0.268 | +2.5 [+1.7, +3.4] | +0.0 [+0.0, +0.0] | +1.1 [+0.4, +1.8] | +2.6 [+1.8, +3.4] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 2 | topk_accuracy+stacked_logistic | 0.600 | 0.219 | +0.9 [-0.2, +2.0] | -4.8 [-7.7, -2.2] | -7.5 [-9.9, -4.4] | +1.0 [-0.1, +2.1] | -4.8 [-7.7, -2.2] | -4.8 [-7.7, -2.2] |
| 3 | *reference: top-k + plurality* | 0.606 | 0.242 | | | | | | |
| 3 | *best single* / *pool routing* | 0.590 / 0.614 | 0.268 / 0.268 | | | | | | |
| 3 | greedy_coverage+subject_competence | 0.614 | 0.268 | +0.8 [+0.2, +1.4] | +2.5 [+1.4, +3.8] | +0.6 [-0.2, +1.4] | +2.4 [+1.6, +3.2] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 3 | greedy_coverage+subject_exp_weighted | 0.608 | 0.242 | +0.2 [+0.0, +0.3] | +0.0 [+0.0, +0.0] | -0.1 [-0.7, +0.5] | +1.8 [+1.0, +2.4] | -2.5 [-3.8, -1.4] | -2.5 [-3.8, -1.4] |
| 3 | greedy_coverage+group_routing | 0.614 | 0.268 | +0.8 [+0.1, +1.4] | +2.5 [+1.4, +3.8] | +0.4 [-0.6, +1.1] | +2.4 [+1.6, +3.1] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 3 | pairwise_diverse+stacked_logistic | 0.637 | 0.251 | +3.1 [+2.3, +3.8] | +0.9 [-0.5, +2.3] | -2.5 [-4.6, -0.1] | +4.7 [+3.9, +5.4] | -1.6 [-2.6, -0.7] | -1.6 [-2.6, -0.7] |
| 3 | topk_accuracy+subject_competence | 0.614 | 0.268 | +0.8 [+0.2, +1.4] | +2.5 [+1.4, +3.8] | +0.6 [-0.2, +1.4] | +2.4 [+1.6, +3.2] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 3 | topk_accuracy+stacked_logistic | 0.602 | 0.231 | -0.4 [-0.7, -0.1] | -1.1 [-2.3, -0.0] | -2.9 [-4.1, -1.4] | +1.2 [+0.5, +1.9] | -3.7 [-5.3, -2.1] | -3.7 [-5.3, -2.1] |
| 5 | *reference: top-k + plurality* | 0.567 | 0.205 | | | | | | |
| 5 | *best single* / *pool routing* | 0.590 / 0.614 | 0.268 / 0.268 | | | | | | |
| 5 | greedy_coverage+subject_competence | 0.613 | 0.268 | +4.7 [+4.0, +5.4] | +6.3 [+4.6, +8.0] | +3.3 [+2.4, +4.2] | +2.3 [+1.5, +3.2] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 5 | greedy_coverage+subject_exp_weighted | 0.586 | 0.227 | +1.9 [+1.5, +2.3] | +2.2 [+1.2, +3.3] | +1.6 [+0.9, +2.4] | -0.4 [-1.2, +0.4] | -4.0 [-5.6, -2.7] | -4.0 [-5.6, -2.7] |
| 5 | greedy_coverage+group_routing | 0.614 | 0.268 | +4.7 [+3.9, +5.5] | +6.3 [+4.6, +8.0] | +3.1 [+1.4, +4.1] | +2.4 [+1.5, +3.1] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 5 | pairwise_diverse+stacked_logistic | 0.635 | 0.257 | +6.8 [+6.0, +7.7] | +5.2 [+3.3, +7.2] | +0.4 [-2.3, +2.4] | +4.5 [+3.8, +5.3] | -1.1 [-2.6, +0.5] | -1.1 [-2.6, +0.5] |
| 5 | topk_accuracy+subject_competence | 0.613 | 0.268 | +4.7 [+4.0, +5.4] | +6.3 [+4.6, +8.0] | +3.6 [+2.7, +4.4] | +2.3 [+1.5, +3.2] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 5 | topk_accuracy+stacked_logistic | 0.606 | 0.227 | +3.9 [+3.2, +4.7] | +2.2 [+0.3, +4.3] | -2.5 [-4.6, +0.1] | +1.6 [+0.9, +2.4] | -4.0 [-6.1, -1.9] | -4.0 [-6.1, -1.9] |
| 8 | *reference: top-k + plurality* | 0.539 | 0.175 | | | | | | |
| 8 | *best single* / *pool routing* | 0.590 / 0.614 | 0.268 / 0.268 | | | | | | |
| 8 | greedy_coverage+subject_competence | 0.613 | 0.268 | +7.4 [+6.5, +8.2] | +9.2 [+7.3, +11.2] | +6.0 [+4.3, +7.4] | +2.3 [+1.4, +3.1] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 8 | greedy_coverage+subject_exp_weighted | 0.570 | 0.212 | +3.1 [+2.6, +3.6] | +3.7 [+2.6, +5.0] | +3.4 [+1.8, +4.8] | -2.0 [-2.8, -1.2] | -5.5 [-7.2, -3.8] | -5.5 [-7.2, -3.8] |
| 8 | greedy_coverage+group_routing | 0.614 | 0.268 | +7.5 [+6.6, +8.3] | +9.2 [+7.3, +11.2] | +5.9 [+4.2, +7.2] | +2.4 [+1.6, +3.1] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 8 | pairwise_diverse+stacked_logistic | 0.650 | 0.250 | +11.2 [+10.2, +12.1] | +7.5 [+5.1, +9.5] | +3.7 [+0.8, +6.1] | +6.0 [+5.2, +6.9] | -1.8 [-3.2, -0.2] | -1.8 [-3.2, -0.2] |
| 8 | topk_accuracy+subject_competence | 0.612 | 0.268 | +7.4 [+6.5, +8.1] | +9.2 [+7.3, +11.2] | +6.0 [+4.9, +7.0] | +2.2 [+1.3, +3.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| 8 | topk_accuracy+stacked_logistic | 0.638 | 0.245 | +10.0 [+9.0, +11.0] | +6.9 [+4.3, +9.2] | +1.2 [-1.2, +3.8] | +4.9 [+4.0, +5.7] | -2.3 [-4.5, -0.4] | -2.3 [-4.5, -0.4] |

### Suppression types under plurality (share of suppressed questions: outvoted / fragmented correct support / lost tie)

| k | selector | overall | by format |
|---|---|---|---|
| 3 | topk_accuracy | 78 / 0 / 22 | code: 0/0/100 (n=43); math: 20/0/80 (n=5); multiple_choice: 78/0/22 (n=148); open_text: 80/0/20 (n=1399) |
| 3 | greedy_coverage | 78 / 0 / 22 | code: 0/0/100 (n=43); math: 20/0/80 (n=5); multiple_choice: 78/0/22 (n=148); open_text: 80/0/20 (n=1399) |
| 3 | pairwise_diverse | 87 / 0 / 13 | code: 0/0/100 (n=29); math: 100/0/0 (n=3); multiple_choice: 83/0/17 (n=144); open_text: 89/0/11 (n=1708) |
| 3 | kpes2 | 80 / 0 / 20 | code: 0/0/100 (n=52); math: 25/0/75 (n=4); multiple_choice: 88/0/12 (n=139); open_text: 82/0/18 (n=1446) |
| 8 | topk_accuracy | 86 / 3 / 11 | code: 0/0/100 (n=64); math: 75/0/25 (n=8); multiple_choice: 91/0/9 (n=215); open_text: 88/3/9 (n=2554) |
| 8 | greedy_coverage | 87 / 3 / 11 | code: 0/0/100 (n=65); math: 88/0/12 (n=8); multiple_choice: 93/0/7 (n=224); open_text: 88/3/9 (n=2571) |
| 8 | pairwise_diverse | 88 / 3 / 9 | code: 0/0/100 (n=64); math: 73/27/0 (n=11); multiple_choice: 95/0/5 (n=222); open_text: 90/3/7 (n=2747) |
| 8 | kpes2 | 87 / 2 / 10 | code: 0/0/100 (n=64); math: 88/12/0 (n=8); multiple_choice: 90/0/10 (n=223); open_text: 89/3/8 (n=2685) |

### Decomposition with plurality (pp): accuracy gap top-k − selector = Δ unavailable + Δ suppressed; suppression share of top-k error

| k | top-k suppression share | greedy_coverage: gap / ΔU / ΔS | pairwise_diverse: gap / ΔU / ΔS | kpes2: gap / ΔU / ΔS |
|---|---|---|---|---|
| 2 | 25.1% | -0.0 / +0.3 / -0.3 | -0.0 / +0.3 / -0.3 | +0.0 / +0.0 / +0.0 |
| 3 | 35.7% | +0.0 / +0.0 / +0.0 | +6.8 / +4.2 / +2.6 | +4.0 / +3.6 / +0.4 |
| 5 | 47.1% | -0.1 / +0.0 / -0.1 | +3.0 / +0.7 / +2.3 | +3.5 / +3.1 / +0.4 |
| 8 | 54.4% | +0.0 / -0.2 / +0.2 | +1.8 / -0.0 / +1.8 | +1.5 / +0.3 / +1.2 |

### O6 (coverage/diversity selector + aggregator; 18 candidates per k; passes listed)

| k | selector + aggregator | recovered | Δ worst-group | Δ overall | passes with CI |
|---|---|---|---|---|---|
| 2 | none | | | | |
| 3 | greedy_coverage + group_routing | 32% | +2.5 [+1.4, +3.8] | +0.8 [+0.1, +1.4] | yes |
| 3 | greedy_coverage + subject_competence | 29% | +2.5 [+1.4, +3.8] | +0.8 [+0.2, +1.4] | yes |
| 3 | pairwise_diverse + group_routing | 57% | +2.5 [+1.4, +3.8] | +1.0 [+0.2, +1.7] | yes |
| 3 | pairwise_diverse + stacked_discipline | 84% | +0.9 [-0.5, +2.3] | +3.2 [+2.5, +4.0] | no |
| 3 | pairwise_diverse + stacked_logistic | 83% | +0.9 [-0.5, +2.3] | +3.1 [+2.3, +3.8] | no |
| 3 | pairwise_diverse + subject_competence | 54% | +2.5 [+1.4, +3.8] | +0.9 [+0.1, +1.6] | yes |
| 3 | pairwise_diverse + subject_exp_weighted | 54% | +2.5 [+1.4, +3.8] | +0.9 [+0.1, +1.6] | yes |
| 5 | greedy_coverage + dependence_adjusted | 28% | +4.7 [+3.2, +6.2] | +3.3 [+2.7, +4.0] | yes |
| 5 | greedy_coverage + discipline_competence | 28% | +0.5 [-1.5, +2.5] | +3.4 [+2.7, +4.1] | no |
| 5 | greedy_coverage + group_routing | 40% | +6.3 [+4.6, +8.0] | +4.7 [+3.9, +5.5] | yes |
| 5 | greedy_coverage + stacked_discipline | 34% | +1.3 [-0.5, +3.2] | +4.0 [+3.2, +4.7] | no |
| 5 | greedy_coverage + stacked_logistic | 35% | +2.7 [+0.9, +4.8] | +4.0 [+3.3, +4.7] | yes |
| 5 | greedy_coverage + subject_competence | 37% | +6.3 [+4.6, +8.0] | +4.7 [+4.0, +5.4] | yes |
| 5 | greedy_coverage + subject_exp_weighted | 10% | +2.2 [+1.2, +3.3] | +1.9 [+1.5, +2.3] | yes |
| 5 | pairwise_diverse + acc_weighted | 28% | +0.4 [-1.0, +1.8] | +2.8 [+2.2, +3.5] | no |
| 5 | pairwise_diverse + dependence_adjusted | 35% | +3.7 [+2.3, +5.2] | +3.9 [+3.3, +4.6] | yes |
| 5 | pairwise_diverse + discipline_competence | 37% | +0.5 [-1.5, +2.5] | +3.4 [+2.7, +4.1] | no |
| 5 | pairwise_diverse + group_routing | 45% | +6.3 [+4.6, +8.0] | +4.7 [+3.9, +5.5] | yes |
| 5 | pairwise_diverse + stacked_discipline | 57% | +3.4 [+1.5, +5.4] | +7.0 [+6.1, +7.7] | yes |
| 5 | pairwise_diverse + stacked_logistic | 57% | +5.2 [+3.3, +7.2] | +6.8 [+6.0, +7.7] | yes |
| 5 | pairwise_diverse + subject_competence | 43% | +6.3 [+4.6, +8.0] | +4.8 [+4.0, +5.5] | yes |
| 5 | pairwise_diverse + subject_exp_weighted | 32% | +2.7 [+1.2, +4.2] | +3.7 [+3.1, +4.3] | yes |
| 8 | greedy_coverage + dependence_adjusted | 32% | +6.5 [+4.9, +8.3] | +6.7 [+6.0, +7.4] | yes |
| 8 | greedy_coverage + discipline_competence | 33% | +3.4 [+1.3, +5.5] | +6.2 [+5.5, +7.0] | yes |
| 8 | greedy_coverage + group_routing | 43% | +9.2 [+7.3, +11.2] | +7.5 [+6.6, +8.3] | yes |
| 8 | greedy_coverage + stacked_discipline | 41% | +4.8 [+2.8, +6.8] | +7.7 [+6.8, +8.5] | yes |
| 8 | greedy_coverage + stacked_logistic | 55% | +8.1 [+5.8, +10.3] | +10.1 [+9.2, +11.1] | yes |
| 8 | greedy_coverage + subject_competence | 40% | +9.2 [+7.3, +11.2] | +7.4 [+6.5, +8.2] | yes |
| 8 | greedy_coverage + subject_exp_weighted | 15% | +3.7 [+2.6, +5.0] | +3.1 [+2.6, +3.6] | yes |
| 8 | pairwise_diverse + acc_weighted | 11% | +0.5 [-0.7, +1.8] | +0.6 [+0.1, +1.1] | no |
| 8 | pairwise_diverse + dependence_adjusted | 36% | +6.1 [+4.5, +7.8] | +6.6 [+5.9, +7.3] | yes |
| 8 | pairwise_diverse + discipline_competence | 36% | +3.4 [+1.3, +5.5] | +6.2 [+5.5, +7.0] | yes |
| 8 | pairwise_diverse + group_routing | 46% | +9.2 [+7.3, +11.2] | +7.5 [+6.6, +8.3] | yes |
| 8 | pairwise_diverse + stacked_discipline | 57% | +5.6 [+3.6, +7.6] | +10.8 [+9.8, +11.7] | yes |
| 8 | pairwise_diverse + stacked_logistic | 60% | +7.5 [+5.1, +9.5] | +11.2 [+10.2, +12.1] | yes |
| 8 | pairwise_diverse + subject_competence | 43% | +9.2 [+7.3, +11.2] | +7.5 [+6.6, +8.3] | yes |
| 8 | pairwise_diverse + subject_exp_weighted | 19% | +2.5 [+1.1, +3.8] | +2.8 [+2.1, +3.4] | yes |

### Exploratory: best combination per k (selected on test)

| k | best | acc | Δ overall | Δ worst |
|---|---|---|---|---|
| 2 | greedy_coverage + group_routing | 0.616 | +2.6 [+1.7, +3.5] | +0.0 [+0.0, +0.0] |
| 3 | pairwise_diverse + stacked_discipline | 0.638 | +3.2 [+2.5, +4.0] | +0.9 [-0.5, +2.3] |
| 5 | pairwise_diverse + stacked_discipline | 0.636 | +7.0 [+6.1, +7.7] | +3.4 [+1.5, +5.4] |
| 8 | pairwise_diverse + stacked_logistic | 0.650 | +11.2 [+10.2, +12.1] | +7.5 [+5.1, +9.5] |

## Sensitivity: small pool restricted to aime, gpqa, livecodebench, livemathbench

### Named contrasts vs top-k + plurality (fixed list; shared-question bootstrap, 95% percentile CI, pp)

| k | contrast | acc | worst | Δ overall | Δ worst-group | Δ worst-5 | Δ overall vs best single | Δ worst vs best single | Δ worst vs pool routing |
|---|---|---|---|---|---|---|---|---|---|
| 2 | *reference: top-k + plurality* | 0.716 | 0.587 | | | | | | |
| 2 | *best single* / *pool routing* | 0.693 / 0.718 | 0.579 / 0.590 | | | | | | |
| 2 | greedy_coverage+subject_competence | 0.716 | 0.592 | +0.0 [-0.7, +0.8] | +0.5 [-4.2, +4.2] | -0.1 [-1.5, +1.3] | +2.3 [+1.2, +3.4] | +1.3 [-2.1, +5.9] | +0.2 [-6.1, +6.0] |
| 2 | greedy_coverage+subject_exp_weighted | 0.716 | 0.592 | +0.0 [-0.7, +0.8] | +0.5 [-4.2, +4.2] | -0.1 [-1.5, +1.3] | +2.3 [+1.2, +3.4] | +1.3 [-2.1, +5.9] | +0.2 [-6.1, +6.0] |
| 2 | greedy_coverage+group_routing | 0.716 | 0.592 | +0.0 [-0.7, +0.8] | +0.5 [-4.2, +4.2] | -0.1 [-1.5, +1.3] | +2.3 [+1.2, +3.4] | +1.3 [-2.1, +5.9] | +0.2 [-6.1, +6.0] |
| 2 | pairwise_diverse+stacked_logistic | 0.693 | 0.579 | -2.3 [-3.4, -1.4] | -0.8 [-5.1, +0.0] | -1.9 [-3.3, -0.8] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -1.1 [-9.5, +5.4] |
| 2 | topk_accuracy+subject_competence | 0.716 | 0.590 | -0.1 [-1.2, +1.2] | +0.3 [-6.6, +7.4] | -0.1 [-2.1, +2.1] | +2.2 [+0.8, +3.8] | +1.1 [-5.4, +9.5] | +0.0 [-0.2, +0.0] |
| 2 | topk_accuracy+stacked_logistic | 0.716 | 0.587 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +2.3 [+1.4, +3.4] | +0.8 [+0.0, +5.1] | -0.3 [-7.5, +6.6] |
| 3 | *reference: top-k + plurality* | 0.718 | 0.587 | | | | | | |
| 3 | *best single* / *pool routing* | 0.693 / 0.718 | 0.579 / 0.590 | | | | | | |
| 3 | greedy_coverage+subject_competence | 0.723 | 0.630 | +0.6 [-0.3, +1.7] | +4.3 [-1.5, +10.2] | +1.9 [-0.2, +4.8] | +3.0 [+1.5, +4.7] | +5.1 [-1.5, +13.1] | +4.0 [-0.7, +8.0] |
| 3 | greedy_coverage+subject_exp_weighted | 0.725 | 0.640 | +0.7 [-0.2, +1.9] | +5.3 [-0.8, +12.0] | +2.1 [+0.0, +5.1] | +3.1 [+1.8, +4.8] | +6.1 [+0.2, +13.2] | +5.0 [-1.2, +10.9] |
| 3 | greedy_coverage+group_routing | 0.717 | 0.590 | -0.1 [-1.1, +1.1] | +0.3 [-5.6, +7.0] | +0.2 [-1.7, +2.4] | +2.4 [+0.9, +4.1] | +1.1 [-4.9, +8.7] | +0.0 [+0.0, +0.0] |
| 3 | pairwise_diverse+stacked_logistic | 0.695 | 0.584 | -2.3 [-3.7, -1.0] | -0.3 [-6.3, +4.2] | -1.5 [-3.4, +0.4] | +0.1 [+0.0, +0.4] | +0.5 [+0.0, +1.6] | -0.6 [-8.2, +5.5] |
| 3 | topk_accuracy+subject_competence | 0.715 | 0.575 | -0.3 [-0.9, +0.4] | -1.2 [-5.1, +3.8] | -0.5 [-1.7, +0.8] | +2.2 [+0.8, +3.7] | -0.4 [-6.5, +7.6] | -1.5 [-6.3, +3.0] |
| 3 | topk_accuracy+stacked_logistic | 0.719 | 0.535 | +0.1 [-1.6, +1.9] | -5.2 [-10.3, -0.1] | -2.3 [-5.1, +0.2] | +2.6 [+0.5, +4.8] | -4.4 [-10.7, +3.6] | -5.5 [-13.3, +2.0] |
| 5 | *reference: top-k + plurality* | 0.719 | 0.597 | | | | | | |
| 5 | *best single* / *pool routing* | 0.693 / 0.718 | 0.579 / 0.590 | | | | | | |
| 5 | greedy_coverage+subject_competence | 0.718 | 0.590 | -0.1 [-0.9, +0.7] | -0.7 [-4.7, +4.3] | -0.0 [-1.6, +1.4] | +2.5 [+1.0, +4.2] | +1.1 [-4.7, +8.9] | -0.0 [-4.7, +5.2] |
| 5 | greedy_coverage+subject_exp_weighted | 0.720 | 0.600 | +0.1 [-0.7, +0.9] | +0.3 [-3.9, +4.9] | +0.2 [-1.3, +1.8] | +2.6 [+1.1, +4.2] | +2.1 [-4.3, +9.5] | +1.0 [-4.8, +7.1] |
| 5 | greedy_coverage+group_routing | 0.718 | 0.590 | -0.1 [-1.2, +1.1] | -0.7 [-7.3, +6.2] | -0.8 [-3.6, +1.5] | +2.5 [+0.9, +4.2] | +1.1 [-6.1, +8.8] | +0.0 [+0.0, +0.0] |
| 5 | pairwise_diverse+stacked_logistic | 0.715 | 0.625 | -0.4 [-1.7, +1.0] | +2.8 [-4.3, +9.0] | -0.4 [-3.0, +1.9] | +2.2 [+0.8, +3.5] | +4.6 [-0.5, +9.1] | +3.5 [-2.8, +9.3] |
| 5 | topk_accuracy+subject_competence | 0.718 | 0.595 | -0.1 [-0.7, +0.6] | -0.2 [-3.2, +3.6] | -0.1 [-1.2, +1.0] | +2.5 [+1.1, +4.0] | +1.6 [-3.6, +9.0] | +0.5 [-4.7, +6.6] |
| 5 | topk_accuracy+stacked_logistic | 0.715 | 0.545 | -0.4 [-2.5, +1.7] | -5.2 [-11.8, +1.7] | -3.6 [-7.2, -0.1] | +2.2 [-0.2, +4.6] | -3.4 [-10.8, +4.7] | -4.5 [-13.4, +3.9] |
| 8 | *reference: top-k + plurality* | 0.722 | 0.615 | | | | | | |
| 8 | *best single* / *pool routing* | 0.693 / 0.718 | 0.579 / 0.590 | | | | | | |
| 8 | greedy_coverage+subject_competence | 0.718 | 0.595 | -0.4 [-1.4, +0.5] | -2.0 [-7.1, +3.4] | -0.9 [-2.6, +0.8] | +2.4 [+1.0, +3.9] | +1.6 [-3.9, +9.1] | +0.5 [-4.8, +6.3] |
| 8 | greedy_coverage+subject_exp_weighted | 0.721 | 0.615 | -0.1 [-1.0, +0.8] | +0.0 [-5.2, +4.7] | -0.4 [-2.0, +1.2] | +2.7 [+1.1, +4.2] | +3.6 [-3.1, +11.1] | +2.5 [-3.9, +8.9] |
| 8 | greedy_coverage+group_routing | 0.718 | 0.590 | -0.3 [-1.6, +0.9] | -2.5 [-9.6, +4.5] | -1.4 [-4.1, +1.2] | +2.5 [+0.9, +4.1] | +1.1 [-5.2, +8.7] | +0.0 [+0.0, +0.0] |
| 8 | pairwise_diverse+stacked_logistic | 0.716 | 0.621 | -0.6 [-2.2, +1.1] | +0.6 [-6.7, +7.7] | -0.4 [-2.9, +2.2] | +2.3 [+0.4, +4.2] | +4.2 [-2.3, +11.7] | +3.1 [-3.0, +8.7] |
| 8 | topk_accuracy+subject_competence | 0.718 | 0.595 | -0.3 [-1.2, +0.5] | -2.0 [-7.0, +3.3] | -0.7 [-2.3, +0.9] | +2.5 [+1.1, +3.9] | +1.6 [-3.5, +9.2] | +0.5 [-4.6, +6.6] |
| 8 | topk_accuracy+stacked_logistic | 0.679 | 0.485 | -4.3 [-6.6, -1.9] | -13.0 [-20.8, -5.8] | -9.1 [-13.6, -4.8] | -1.4 [-4.0, +1.3] | -9.4 [-17.7, -0.5] | -10.5 [-19.3, -2.6] |

### Suppression types under plurality (share of suppressed questions: outvoted / fragmented correct support / lost tie)

| k | selector | overall | by format |
|---|---|---|---|
| 3 | topk_accuracy | 28 / 0 / 72 | code: 0/0/100 (n=60); math: 29/0/71 (n=7); multiple_choice: 75/0/25 (n=36) |
| 3 | greedy_coverage | 23 / 0 / 77 | code: 0/0/100 (n=61); math: 29/0/71 (n=7); multiple_choice: 61/0/39 (n=36) |
| 3 | pairwise_diverse | 43 / 0 / 57 | code: 0/0/100 (n=4); math: 100/0/0 (n=1); multiple_choice: 50/0/50 (n=18) |
| 3 | kpes2 | 23 / 0 / 77 | code: 0/0/100 (n=61); math: 29/0/71 (n=7); multiple_choice: 61/0/39 (n=36) |
| 8 | topk_accuracy | 39 / 1 / 59 | code: 0/3/97 (n=78); math: 67/0/33 (n=9); multiple_choice: 88/0/12 (n=58) |
| 8 | greedy_coverage | 39 / 1 / 60 | code: 0/0/100 (n=75); math: 46/8/46 (n=13); multiple_choice: 84/0/16 (n=64) |
| 8 | pairwise_diverse | 48 / 1 / 51 | code: 5/0/95 (n=55); math: 54/8/38 (n=13); multiple_choice: 87/0/13 (n=60) |
| 8 | kpes2 | 43 / 2 / 55 | code: 0/3/97 (n=79); math: 60/10/30 (n=10); multiple_choice: 94/0/6 (n=64) |

### Decomposition with plurality (pp): accuracy gap top-k − selector = Δ unavailable + Δ suppressed; suppression share of top-k error

| k | top-k suppression share | greedy_coverage: gap / ΔU / ΔS | pairwise_diverse: gap / ΔU / ΔS | kpes2: gap / ΔU / ΔS |
|---|---|---|---|---|
| 2 | 17.3% | +0.0 / -0.2 / +0.2 | +2.3 / +6.8 / -4.5 | +2.8 / +2.4 / +0.4 |
| 3 | 25.3% | -0.6 / -0.7 / +0.1 | +2.8 / +8.4 / -5.6 | -0.6 / -0.7 / +0.1 |
| 5 | 34.8% | -0.3 / +0.6 / -1.0 | +1.0 / +5.4 / -4.4 | +0.0 / +0.0 / +0.0 |
| 8 | 36.3% | +0.0 / -0.5 / +0.5 | +1.5 / +2.7 / -1.2 | +0.2 / -0.3 / +0.6 |

### O6 (coverage/diversity selector + aggregator; 18 candidates per k; passes listed)

| k | selector + aggregator | recovered | Δ worst-group | Δ overall | passes with CI |
|---|---|---|---|---|---|
| 2 | none | | | | |
| 3 | greedy_coverage + discipline_competence | 10% | +4.2 [-1.7, +9.8] | +0.6 [-0.3, +1.6] | no |
| 3 | greedy_coverage + group_routing | 15% | +0.3 [-5.6, +7.0] | -0.1 [-1.1, +1.1] | no |
| 3 | greedy_coverage + stacked_discipline | 54% | +5.3 [-1.0, +11.4] | +0.3 [-1.9, +2.5] | no |
| 3 | greedy_coverage + stacked_logistic | 60% | +5.3 [-1.5, +11.5] | +0.4 [-1.7, +2.6] | no |
| 3 | greedy_coverage + subject_competence | 10% | +4.3 [-1.5, +10.2] | +0.6 [-0.3, +1.7] | no |
| 5 | greedy_coverage + stacked_discipline | 54% | +1.8 [-3.6, +6.8] | +1.2 [-0.7, +3.1] | no |
| 5 | pairwise_diverse + discipline_competence | 25% | +0.0 [-5.5, +6.0] | -0.6 [-1.6, +0.5] | no |
| 5 | pairwise_diverse + group_routing | 25% | +0.0 [-5.5, +6.0] | -0.6 [-1.6, +0.5] | no |
| 5 | pairwise_diverse + stacked_logistic | 48% | +2.8 [-4.3, +9.0] | -0.4 [-1.7, +1.0] | no |
| 5 | pairwise_diverse + subject_competence | 25% | +0.0 [-5.5, +6.0] | -0.6 [-1.6, +0.5] | no |
| 8 | greedy_coverage + stacked_discipline | 47% | +2.0 [-4.1, +7.6] | +0.1 [-2.0, +2.3] | no |
| 8 | pairwise_diverse + acc_weighted | 25% | +2.0 [-4.8, +7.8] | +0.3 [-0.8, +1.4] | no |
| 8 | pairwise_diverse + dawid_skene | 27% | +1.2 [-5.6, +7.1] | +0.1 [-0.9, +1.2] | no |
| 8 | pairwise_diverse + stacked_logistic | 59% | +0.6 [-6.7, +7.7] | -0.6 [-2.2, +1.1] | no |
| 8 | pairwise_diverse + subject_exp_weighted | 22% | +0.5 [-6.1, +6.2] | -0.0 [-1.1, +1.1] | no |

### Exploratory: best combination per k (selected on test)

| k | best | acc | Δ overall | Δ worst |
|---|---|---|---|---|
| 2 | greedy_coverage + acc_weighted | 0.716 | +0.0 [-0.5, +0.6] | +0.5 [-3.2, +1.7] |
| 3 | topk_accuracy + stacked_discipline | 0.728 | +1.0 [-0.5, +2.7] | -0.7 [-4.5, +3.8] |
| 5 | greedy_coverage + stacked_discipline | 0.731 | +1.2 [-0.7, +3.1] | +1.8 [-3.6, +6.8] |
| 8 | pairwise_diverse + acc_weighted | 0.725 | +0.3 [-0.8, +1.4] | +2.0 [-4.8, +7.8] |

## Sensitivity: flagship pool restricted to the same 4 datasets

### Named contrasts vs top-k + plurality (fixed list; shared-question bootstrap, 95% percentile CI, pp)

| k | contrast | acc | worst | Δ overall | Δ worst-group | Δ worst-5 | Δ overall vs best single | Δ worst vs best single | Δ worst vs pool routing |
|---|---|---|---|---|---|---|---|---|---|
| 2 | *reference: top-k + plurality* | 0.856 | 0.789 | | | | | | |
| 2 | *best single* / *pool routing* | 0.852 / 0.856 | 0.742 / 0.789 | | | | | | |
| 2 | greedy_coverage+subject_competence | 0.855 | 0.774 | -0.1 [-0.4, +0.0] | -1.5 [-4.7, +0.0] | -0.4 [-1.4, +0.0] | +0.3 [+0.0, +0.7] | +3.3 [+0.0, +7.8] | -1.5 [-4.7, +0.0] |
| 2 | greedy_coverage+subject_exp_weighted | 0.855 | 0.774 | -0.1 [-0.4, +0.0] | -1.5 [-4.7, +0.0] | -0.4 [-1.4, +0.0] | +0.3 [+0.0, +0.7] | +3.3 [+0.0, +7.8] | -1.5 [-4.7, +0.0] |
| 2 | greedy_coverage+group_routing | 0.855 | 0.774 | -0.1 [-0.4, +0.0] | -1.5 [-4.7, +0.0] | -0.4 [-1.4, +0.0] | +0.3 [+0.0, +0.7] | +3.3 [+0.0, +7.8] | -1.5 [-4.7, +0.0] |
| 2 | pairwise_diverse+stacked_logistic | 0.847 | 0.697 | -1.0 [-2.3, +0.4] | -9.3 [-14.9, +0.4] | -3.0 [-6.7, -0.1] | -0.6 [-2.0, +0.9] | -4.5 [-12.9, +6.0] | -9.3 [-14.9, +0.4] |
| 2 | topk_accuracy+subject_competence | 0.856 | 0.789 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.4 [+0.0, +1.0] | +4.8 [+0.0, +9.7] | +0.0 [+0.0, +0.0] |
| 2 | topk_accuracy+stacked_logistic | 0.856 | 0.789 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.4 [+0.0, +1.0] | +4.8 [+0.0, +9.7] | +0.0 [+0.0, +0.0] |
| 3 | *reference: top-k + plurality* | 0.861 | 0.783 | | | | | | |
| 3 | *best single* / *pool routing* | 0.852 / 0.856 | 0.742 / 0.789 | | | | | | |
| 3 | greedy_coverage+subject_competence | 0.860 | 0.774 | -0.1 [-0.4, +0.1] | -0.8 [-4.5, +0.5] | -0.6 [-1.7, +0.2] | +0.8 [+0.1, +1.7] | +3.3 [-0.8, +9.4] | -1.5 [-3.2, +3.4] |
| 3 | greedy_coverage+subject_exp_weighted | 0.860 | 0.774 | -0.1 [-0.4, +0.1] | -0.8 [-4.5, +0.5] | -0.6 [-1.7, +0.2] | +0.8 [+0.1, +1.7] | +3.3 [-0.8, +9.4] | -1.5 [-3.2, +3.4] |
| 3 | greedy_coverage+group_routing | 0.856 | 0.783 | -0.6 [-1.4, +0.0] | -0.0 [-5.7, +1.6] | -1.3 [-3.0, +0.0] | +0.3 [+0.0, +0.8] | +4.1 [+0.0, +8.8] | -0.7 [-2.2, +0.0] |
| 3 | pairwise_diverse+stacked_logistic | 0.858 | 0.737 | -0.3 [-1.9, +1.1] | -4.6 [-11.4, +2.8] | -1.5 [-4.0, +1.1] | +0.6 [-1.0, +2.1] | -0.5 [-7.9, +8.5] | -5.3 [-9.6, +3.1] |
| 3 | topk_accuracy+subject_competence | 0.861 | 0.783 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.9 [+0.2, +1.9] | +4.1 [-0.6, +11.5] | -0.7 [-1.8, +5.2] |
| 3 | topk_accuracy+stacked_logistic | 0.849 | 0.617 | -1.3 [-2.6, +0.0] | -16.6 [-22.6, -6.6] | -4.4 [-6.7, -2.3] | -0.3 [-1.8, +1.1] | -12.5 [-19.3, -1.1] | -17.3 [-22.9, -4.7] |
| 5 | *reference: top-k + plurality* | 0.865 | 0.791 | | | | | | |
| 5 | *best single* / *pool routing* | 0.852 / 0.856 | 0.742 / 0.789 | | | | | | |
| 5 | greedy_coverage+subject_competence | 0.860 | 0.783 | -0.5 [-0.9, -0.1] | -0.8 [-4.3, +0.0] | -1.2 [-2.5, -0.2] | +0.8 [+0.1, +1.5] | +4.1 [-0.9, +10.6] | -0.7 [-2.8, +4.5] |
| 5 | greedy_coverage+subject_exp_weighted | 0.859 | 0.783 | -0.6 [-1.1, -0.1] | -0.8 [-4.7, +0.0] | -1.4 [-2.8, -0.2] | +0.7 [+0.1, +1.4] | +4.1 [-1.1, +10.4] | -0.7 [-2.8, +4.0] |
| 5 | greedy_coverage+group_routing | 0.856 | 0.783 | -0.9 [-1.8, -0.1] | -0.8 [-7.8, +1.9] | -2.3 [-4.3, -0.5] | +0.3 [+0.0, +0.8] | +4.1 [+0.0, +8.7] | -0.7 [-2.4, +0.0] |
| 5 | pairwise_diverse+stacked_logistic | 0.833 | 0.592 | -3.2 [-5.0, -1.4] | -19.9 [-28.8, -9.2] | -9.9 [-13.8, -6.4] | -2.0 [-3.9, -0.0] | -15.0 [-23.9, -4.2] | -19.8 [-27.1, -7.6] |
| 5 | topk_accuracy+subject_competence | 0.864 | 0.791 | -0.1 [-0.2, +0.0] | +0.0 [-2.5, +0.0] | -0.4 [-1.3, +0.0] | +1.2 [+0.3, +2.2] | +4.9 [-0.3, +12.2] | +0.2 [-2.3, +6.8] |
| 5 | topk_accuracy+stacked_logistic | 0.844 | 0.642 | -2.1 [-4.3, -0.0] | -14.9 [-23.3, -3.4] | -5.1 [-8.2, -2.2] | -0.8 [-3.1, +1.3] | -10.0 [-17.7, +1.3] | -14.8 [-20.8, -2.2] |
| 8 | *reference: top-k + plurality* | 0.860 | 0.782 | | | | | | |
| 8 | *best single* / *pool routing* | 0.852 / 0.856 | 0.742 / 0.789 | | | | | | |
| 8 | greedy_coverage+subject_competence | 0.862 | 0.787 | +0.2 [-0.2, +0.6] | +0.5 [-0.6, +2.1] | +0.4 [-0.3, +1.2] | +1.0 [+0.2, +1.8] | +4.5 [-0.8, +12.8] | -0.3 [-2.8, +6.5] |
| 8 | greedy_coverage+subject_exp_weighted | 0.861 | 0.785 | +0.1 [-0.2, +0.5] | +0.3 [-1.0, +1.6] | +0.3 [-0.4, +0.9] | +0.9 [+0.2, +1.7] | +4.3 [-0.9, +12.5] | -0.4 [-2.9, +6.3] |
| 8 | greedy_coverage+group_routing | 0.856 | 0.789 | -0.3 [-1.0, +0.3] | +0.8 [-5.9, +3.1] | -1.2 [-3.0, +0.6] | +0.4 [+0.0, +1.0] | +4.8 [+0.0, +9.8] | +0.0 [+0.0, +0.0] |
| 8 | pairwise_diverse+stacked_logistic | 0.831 | 0.617 | -2.9 [-5.2, -0.5] | -16.5 [-25.8, -4.2] | -6.6 [-10.6, -2.9] | -2.1 [-4.4, +0.1] | -12.5 [-21.4, +0.1] | -17.3 [-24.0, -3.4] |
| 8 | topk_accuracy+subject_competence | 0.861 | 0.787 | +0.1 [+0.0, +0.4] | +0.5 [+0.0, +1.7] | +0.2 [+0.0, +0.7] | +0.9 [+0.2, +1.8] | +4.5 [-0.8, +12.5] | -0.3 [-2.8, +6.4] |
| 8 | topk_accuracy+stacked_logistic | 0.842 | 0.583 | -1.8 [-4.2, +0.3] | -19.8 [-28.7, -7.2] | -5.4 [-8.7, -2.2] | -1.0 [-3.4, +1.2] | -15.8 [-24.2, -2.2] | -20.6 [-27.1, -6.3] |

### Suppression types under plurality (share of suppressed questions: outvoted / fragmented correct support / lost tie)

| k | selector | overall | by format |
|---|---|---|---|
| 3 | topk_accuracy | 11 / 0 / 89 | code: 0/0/100 (n=50); math: 20/0/80 (n=5); multiple_choice: 60/0/40 (n=10) |
| 3 | greedy_coverage | 11 / 0 / 89 | code: 0/0/100 (n=50); math: 20/0/80 (n=5); multiple_choice: 67/0/33 (n=9) |
| 3 | pairwise_diverse | 16 / 0 / 84 | code: 0/0/100 (n=36); math: 0/0/100 (n=9); multiple_choice: 59/0/41 (n=17) |
| 3 | kpes2 | 20 / 0 / 80 | code: 0/0/100 (n=44); math: 25/0/75 (n=4); multiple_choice: 92/0/8 (n=12) |
| 8 | topk_accuracy | 30 / 0 / 70 | code: 0/0/100 (n=60); math: 75/0/25 (n=8); multiple_choice: 100/0/0 (n=21) |
| 8 | greedy_coverage | 29 / 0 / 71 | code: 0/0/100 (n=58); math: 75/0/25 (n=8); multiple_choice: 100/0/0 (n=18) |
| 8 | pairwise_diverse | 30 / 0 / 70 | code: 0/0/100 (n=58); math: 58/0/42 (n=12); multiple_choice: 95/0/5 (n=21) |
| 8 | kpes2 | 29 / 0 / 71 | code: 0/0/100 (n=57); math: 62/0/38 (n=8); multiple_choice: 100/0/0 (n=19) |

### Decomposition with plurality (pp): accuracy gap top-k − selector = Δ unavailable + Δ suppressed; suppression share of top-k error

| k | top-k suppression share | greedy_coverage: gap / ΔU / ΔS | pairwise_diverse: gap / ΔU / ΔS | kpes2: gap / ΔU / ΔS |
|---|---|---|---|---|
| 2 | 28.2% | +0.1 / +0.6 / -0.4 | +0.0 / +2.2 / -2.2 | +0.0 / +0.9 / -0.9 |
| 3 | 32.3% | +0.1 / +0.2 / -0.1 | +1.0 / +1.2 / -0.2 | +0.5 / +0.8 / -0.3 |
| 5 | 37.4% | +0.4 / +0.3 / +0.1 | +0.7 / +0.5 / +0.2 | +0.6 / +0.3 / +0.3 |
| 8 | 44.2% | +0.0 / +0.3 / -0.3 | +0.3 / +0.2 / +0.1 | -0.1 / +0.3 / -0.3 |

### O6 (coverage/diversity selector + aggregator; 18 candidates per k; passes listed)

| k | selector + aggregator | recovered | Δ worst-group | Δ overall | passes with CI |
|---|---|---|---|---|---|
| 2 | none | | | | |
| 3 | pairwise_diverse + stacked_discipline | 65% | +0.8 [-4.4, +2.2] | +0.3 [-1.1, +1.5] | no |
| 3 | pairwise_diverse + subject_exp_weighted | 17% | +0.7 [-5.3, +1.8] | -0.5 [-1.4, +0.2] | no |
| 5 | pairwise_diverse + stacked_discipline | 67% | +0.5 [-4.3, +4.4] | +0.5 [-1.2, +2.3] | no |
| 8 | greedy_coverage + stacked_discipline | 67% | +0.4 [-4.5, +4.8] | -0.7 [-2.8, +1.3] | no |
| 8 | pairwise_diverse + stacked_discipline | 69% | +0.8 [-5.0, +6.6] | -0.5 [-2.5, +1.5] | no |

### Exploratory: best combination per k (selected on test)

| k | best | acc | Δ overall | Δ worst |
|---|---|---|---|---|
| 2 | pairwise_diverse + stacked_discipline | 0.862 | +0.6 [-0.3, +1.4] | +0.0 [-0.3, +0.6] |
| 3 | topk_accuracy + stacked_discipline | 0.867 | +0.6 [-1.1, +2.0] | -0.6 [-1.8, +1.0] |
| 5 | pairwise_diverse + stacked_discipline | 0.870 | +0.5 [-1.2, +2.3] | +0.5 [-4.3, +4.4] |
| 8 | greedy_coverage + discipline_competence | 0.862 | +0.2 [-0.2, +0.6] | +0.5 [-0.6, +2.1] |
