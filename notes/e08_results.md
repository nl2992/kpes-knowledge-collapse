# E8 (KPES-4) results: unavailability vs suppression, and aggregation (2026-11-28)

Numbers come from `experiments/e08_summary{,_llmrouterbench,_llmrouterbench_flagship}.json`, produced by `experiments/e08_aggregation.py`. The protocol matches E2–E5:
- 80/20 split stratified by group, seeds 0–4, k ∈ {2, 3, 5, 8}.
- Groups are MMLU subjects (HELM) or datasets (LRB).
- 1,000 paired question-level bootstrap resamples. Worst-group CIs are **BCa** (jackknife over questions); overall CIs are percentile.
- Everything is fit on calibration only, with fixed hyperparameters and no tuning on test.

**Benches.**
- HELM MMLU: 79 models, 57 subjects, 14,042 questions.
- LLMRouterBench "small" pool: 20 open 7–9B models, 18 datasets, 14,041 questions.
- LLMRouterBench "flagship" pool: 12 frontier models (GPT-5, GPT-5-chat, Gemini-2.5-Pro/Flash, Claude-Sonnet-4, DeepSeek-R1/V3, Qwen3-235B ×2, GLM-4.6, Kimi-K2, Intern-S1). It covers the 8 datasets those models all completed, 11,318 questions, keeping the largest split per dataset. "openrouter" is a router, not a model, so it is excluded.

**Fixes made while building E8.** Both affect earlier summaries, which were rerun.
1. `paired_bootstrap_gap(..., "overall")` sorted group means before weighting them by group size. Every earlier *overall*-gap CI was therefore wrong; worst-group and worst-5 CIs were unaffected. After the fix, E2/E4 change by a few tenths of a pp overall and **no O2/O3 verdict changes**. E5 is being rerun.
2. On LLMRouterBench, an aggregate answer used to count as correct only if it matched the *first* correct model's string. 31% of small-pool questions and 11% of flagship questions (code, math, free-form answers) have several distinct correct strings, so this under-counted voted accuracy. An answer is now correct iff some model that gave exactly that answer is scored correct. HELM is unaffected because its answers are letters.

**Added before the first review: two pre-planned variants the user asked to try.** (1) `stacked_discipline`: the stacker with a per-discipline copy of the model indicators. (2) Pooled and regularised KPES-2 (`kpes2_discipline`, `kpes2_blend`; see E4/E5). That makes 8 aggregators × 4 selectors × 4 k per bench. O6 ("some aggregator passes") is a maximum over about 14 candidates per k, so a single CI-pass is weak evidence. The consistent LRB passes, across k and pools, are the robust signal.

## Headline

| | HELM | LRB small | LRB flagship |
|---|---|---|---|
| top-k + plurality accuracy (k = 2 / 3 / 5 / 8) | 0.874 / 0.881 / 0.884 / 0.887 | 0.718 / 0.720 / 0.723 / 0.729 | 0.591 / 0.606 / 0.567 / 0.540 |
| oracle coverage of top-k | 0.897 / 0.930 / 0.948 / 0.958 | 0.789 / 0.822 / 0.855 / 0.886 | 0.693 / 0.747 / 0.771 / 0.789 |
| share of top-k + plurality error that is **suppression** | 18% / 41% / 55% / 63% | 25% / 37% / 48% / 58% | 25% / 36% / 47% / 54% |
| **O6** passes with CIs at | k = 2 only (greedy coverage + Dawid–Skene) | k = 5, 8 | k = 3, 5, 8 |

**Reading.**
- **Suppression is the larger error source at k ≥ 5 on every bench.** The selected ensemble has a correct model, but the aggregate answer is wrong. On HELM, the top-k accuracy advantage over coverage or diversity selection comes almost entirely from suppression. For example, at k = 8, greedy coverage has 2.0 pp less unavailability than top-k but 5.4 pp more suppression.
- **On HELM, aggregation barely matters.** The best combination is top-k + subject-competence weighting, at +0.2 to +0.7 pp overall. O6 passes only at k = 2. At k ≥ 3, the aggregators recover 20–35% of suppressed answers on coverage-selected ensembles, but that does not lift them above top-k + plurality. Frequent MMLU models make similar mistakes, and the remaining minority-correct answers are hard to identify from calibration statistics alone.
- **On LLMRouterBench, aggregation matters a lot.**
  - Small pool: greedy coverage + subject (dataset) competence gives +2.4 / +2.5 pp overall at k = 5 / 8, and +5.3 / +9.1 pp worst-group (BCa CIs exclude 0).
  - Flagship pool: pairwise-diverse + stacked logistic gives +6.9 / +11.1 pp overall at k = 5 / 8, and +5.2 / +7.0 pp worst-group (CIs exclude 0).
  - Plurality is weak here for two reasons. Model quality is uneven across datasets, so competence weighting helps. And free-form answers rarely coincide, so ties are common.
- **Bottom line:** a selector-plus-aggregator pipeline that weights by per-group competence or uses a stacked predictor beats top-k + plurality where model competence differs by domain (LRB). It does not on the homogeneous MMLU pool.

## HELM MMLU (79 models, 57 subjects)

### Accuracy overall / worst-group / worst-5, and suppression recovery vs plurality (mean of 5 seeds)


**k = 2** (oracle coverage: topk_accuracy 0.897, greedy_coverage 0.920, pairwise_diverse 0.909, kpes2 0.905)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.874 / 0.505 / 0.620 | 0.874 / 0.505 / 0.620 | 0.874 / 0.505 / 0.620 | 0.870 / 0.484 / 0.589 |
| acc_weighted | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.870 / 0.484 / 0.589; rec 0% / brk 0.0% |
| subject_competence | 0.875 / 0.492 / 0.620; rec 44% / brk 1.1% | 0.879 / 0.508 / 0.646; rec 41% / brk 1.6% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.870 / 0.484 / 0.589; rec 0% / brk 0.0% |
| discipline_competence | 0.873 / 0.505 / 0.615; rec 21% / brk 0.7% | 0.881 / 0.508 / 0.645; rec 36% / brk 1.1% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.870 / 0.484 / 0.589; rec 0% / brk 0.0% |
| dawid_skene | 0.875 / 0.527 / 0.628; rec 48% / brk 1.2% | 0.872 / 0.530 / 0.639; rec 43% / brk 2.5% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.870 / 0.484 / 0.589; rec 0% / brk 0.0% |
| dependence_adjusted | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.870 / 0.484 / 0.589; rec 0% / brk 0.0% |
| stacked_logistic | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.870 / 0.484 / 0.589; rec 0% / brk 0.0% |
| stacked_discipline | 0.873 / 0.505 / 0.615; rec 21% / brk 0.7% | 0.881 / 0.508 / 0.645; rec 36% / brk 1.1% | 0.874 / 0.505 / 0.620; rec 0% / brk 0.0% | 0.870 / 0.484 / 0.589; rec 0% / brk 0.0% |

**k = 3** (oracle coverage: topk_accuracy 0.930, greedy_coverage 0.940, pairwise_diverse 0.935, kpes2 0.920)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.881 / 0.509 / 0.634 | 0.872 / 0.537 / 0.630 | 0.789 / 0.424 / 0.508 | 0.800 / 0.415 / 0.508 |
| acc_weighted | 0.881 / 0.509 / 0.634; rec 0% / brk 0.0% | 0.873 / 0.537 / 0.626; rec 5% / brk 0.3% | 0.874 / 0.505 / 0.620; rec 64% / brk 1.0% | 0.820 / 0.452 / 0.544; rec 24% / brk 1.2% |
| subject_competence | 0.884 / 0.524 / 0.640; rec 8% / brk 0.2% | 0.879 / 0.518 / 0.649; rec 34% / brk 1.9% | 0.874 / 0.505 / 0.620; rec 64% / brk 1.0% | 0.830 / 0.437 / 0.538; rec 47% / brk 3.2% |
| discipline_competence | 0.883 / 0.524 / 0.639; rec 5% / brk 0.1% | 0.881 / 0.518 / 0.643; rec 32% / brk 1.6% | 0.874 / 0.505 / 0.620; rec 64% / brk 1.0% | 0.824 / 0.437 / 0.538; rec 40% / brk 3.0% |
| dawid_skene | 0.882 / 0.514 / 0.637; rec 5% / brk 0.1% | 0.873 / 0.515 / 0.634; rec 22% / brk 1.7% | 0.874 / 0.505 / 0.620; rec 64% / brk 1.0% | 0.821 / 0.439 / 0.530; rec 30% / brk 1.9% |
| dependence_adjusted | 0.883 / 0.524 / 0.639; rec 8% / brk 0.2% | 0.875 / 0.522 / 0.621; rec 20% / brk 1.3% | 0.874 / 0.505 / 0.620; rec 64% / brk 1.0% | 0.821 / 0.437 / 0.541; rec 31% / brk 2.1% |
| stacked_logistic | 0.883 / 0.524 / 0.639; rec 8% / brk 0.2% | 0.875 / 0.522 / 0.621; rec 20% / brk 1.3% | 0.874 / 0.505 / 0.620; rec 64% / brk 1.0% | 0.821 / 0.447 / 0.542; rec 27% / brk 1.6% |
| stacked_discipline | 0.884 / 0.514 / 0.653; rec 27% / brk 1.2% | 0.880 / 0.518 / 0.643; rec 33% / brk 1.8% | 0.874 / 0.505 / 0.620; rec 64% / brk 1.0% | 0.824 / 0.442 / 0.542; rec 40% / brk 2.9% |

**k = 5** (oracle coverage: topk_accuracy 0.948, greedy_coverage 0.966, pairwise_diverse 0.963, kpes2 0.950)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.884 / 0.550 / 0.650 | 0.864 / 0.517 / 0.624 | 0.773 / 0.373 / 0.458 | 0.807 / 0.390 / 0.510 |
| acc_weighted | 0.885 / 0.552 / 0.650; rec 3% / brk 0.1% | 0.875 / 0.521 / 0.642; rec 23% / brk 1.4% | 0.874 / 0.505 / 0.620; rec 61% / brk 2.0% | 0.820 / 0.458 / 0.541; rec 17% / brk 1.4% |
| subject_competence | 0.887 / 0.544 / 0.658; rec 8% / brk 0.3% | 0.879 / 0.521 / 0.654; rec 32% / brk 2.1% | 0.872 / 0.505 / 0.618; rec 60% / brk 1.9% | 0.827 / 0.453 / 0.548; rec 29% / brk 2.5% |
| discipline_competence | 0.885 / 0.552 / 0.661; rec 4% / brk 0.2% | 0.876 / 0.521 / 0.640; rec 29% / brk 2.1% | 0.874 / 0.505 / 0.620; rec 61% / brk 2.0% | 0.823 / 0.450 / 0.555; rec 20% / brk 1.6% |
| dawid_skene | 0.884 / 0.552 / 0.650; rec 3% / brk 0.2% | 0.874 / 0.508 / 0.635; rec 21% / brk 1.4% | 0.842 / 0.477 / 0.577; rec 42% / brk 1.3% | 0.818 / 0.440 / 0.529; rec 16% / brk 1.5% |
| dependence_adjusted | 0.886 / 0.552 / 0.653; rec 6% / brk 0.2% | 0.875 / 0.522 / 0.621; rec 31% / brk 2.4% | 0.874 / 0.505 / 0.620; rec 61% / brk 2.0% | 0.823 / 0.450 / 0.558; rec 27% / brk 2.8% |
| stacked_logistic | 0.885 / 0.545 / 0.651; rec 10% / brk 0.6% | 0.873 / 0.501 / 0.623; rec 24% / brk 1.9% | 0.874 / 0.505 / 0.620; rec 61% / brk 2.0% | 0.823 / 0.470 / 0.555; rec 22% / brk 2.0% |
| stacked_discipline | 0.887 / 0.555 / 0.665; rec 13% / brk 0.6% | 0.878 / 0.518 / 0.643; rec 32% / brk 2.2% | 0.874 / 0.505 / 0.620; rec 61% / brk 2.0% | 0.823 / 0.450 / 0.552; rec 23% / brk 2.2% |

**k = 8** (oracle coverage: topk_accuracy 0.958, greedy_coverage 0.978, pairwise_diverse 0.980, kpes2 0.973)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.887 / 0.551 / 0.645 | 0.853 / 0.497 / 0.600 | 0.839 / 0.471 / 0.576 | 0.803 / 0.419 / 0.494 |
| acc_weighted | 0.887 / 0.551 / 0.648; rec 2% / brk 0.1% | 0.876 / 0.527 / 0.635; rec 29% / brk 1.5% | 0.869 / 0.527 / 0.628; rec 32% / brk 1.8% | 0.825 / 0.440 / 0.529; rec 20% / brk 1.5% |
| subject_competence | 0.889 / 0.525 / 0.649; rec 7% / brk 0.3% | 0.878 / 0.540 / 0.650; rec 32% / brk 1.7% | 0.870 / 0.535 / 0.637; rec 35% / brk 2.1% | 0.832 / 0.448 / 0.540; rec 30% / brk 2.6% |
| discipline_competence | 0.888 / 0.545 / 0.656; rec 5% / brk 0.2% | 0.877 / 0.520 / 0.642; rec 30% / brk 1.7% | 0.869 / 0.518 / 0.630; rec 34% / brk 2.2% | 0.828 / 0.460 / 0.540; rec 24% / brk 1.9% |
| dawid_skene | 0.886 / 0.554 / 0.643; rec 6% / brk 0.5% | 0.869 / 0.524 / 0.624; rec 20% / brk 1.1% | 0.860 / 0.518 / 0.607; rec 23% / brk 1.4% | 0.815 / 0.450 / 0.521; rec 14% / brk 1.4% |
| dependence_adjusted | 0.888 / 0.549 / 0.663; rec 11% / brk 0.7% | 0.880 / 0.536 / 0.645; rec 34% / brk 1.9% | 0.873 / 0.517 / 0.623; rec 37% / brk 2.1% | 0.830 / 0.468 / 0.551; rec 28% / brk 2.6% |
| stacked_logistic | 0.888 / 0.549 / 0.661; rec 11% / brk 0.7% | 0.879 / 0.527 / 0.643; rec 33% / brk 1.8% | 0.873 / 0.515 / 0.618; rec 35% / brk 1.8% | 0.832 / 0.468 / 0.558; rec 27% / brk 2.2% |
| stacked_discipline | 0.891 / 0.559 / 0.671; rec 15% / brk 0.7% | 0.882 / 0.530 / 0.651; rec 34% / brk 1.7% | 0.876 / 0.521 / 0.639; rec 38% / brk 1.9% | 0.832 / 0.462 / 0.550; rec 28% / brk 2.3% |

### Decomposition with plurality: top-k minus selector (pp)

| k | selector | acc gap (top-k − sel) | Δ unavailable (sel − top-k) | Δ suppressed (sel − top-k) | suppression share of sel error |
|---|---|---|---|---|---|
| 2 | greedy_coverage | +0.0 | -2.3 | +2.3 | 37% |
| 2 | pairwise_diverse | +0.0 | -1.2 | +1.2 | 28% |
| 2 | kpes2 | +0.4 | -0.8 | +1.2 | 27% |
| 3 | greedy_coverage | +0.9 | -1.0 | +1.9 | 53% |
| 3 | pairwise_diverse | +9.2 | -0.6 | +9.8 | 69% |
| 3 | kpes2 | +8.2 | +0.9 | +7.3 | 60% |
| 5 | greedy_coverage | +2.0 | -1.8 | +3.8 | 75% |
| 5 | pairwise_diverse | +11.1 | -1.5 | +12.6 | 84% |
| 5 | kpes2 | +7.7 | -0.1 | +7.8 | 74% |
| 8 | greedy_coverage | +3.4 | -2.0 | +5.4 | 85% |
| 8 | pairwise_diverse | +4.8 | -2.2 | +6.9 | 87% |
| 8 | kpes2 | +8.4 | -1.4 | +9.8 | 86% |

### O6 candidates that pass on point estimates (coverage/diversity selector + non-plurality aggregator)

| k | selector | aggregator | recovered | worst-acc gap vs top-k+plurality (BCa) | overall gap | passes with CIs |
|---|---|---|---|---|---|---|
| 2 | greedy_coverage | dawid_skene | 43% | +2.4 [+0.1, +8.1] | -0.2 [-0.5, +0.1] | yes |
| 2 | greedy_coverage | discipline_competence | 36% | +0.3 [-7.7, +6.3] | +0.7 [+0.4, +0.9] | no |
| 2 | greedy_coverage | stacked_discipline | 36% | +0.3 [-7.7, +6.3] | +0.7 [+0.4, +0.9] | no |
| 2 | greedy_coverage | subject_competence | 41% | +0.3 [-7.2, +6.3] | +0.5 [+0.2, +0.8] | no |
| 3 | greedy_coverage | dawid_skene | 22% | +0.6 [-4.4, +5.9] | -0.8 [-1.2, -0.5] | no |
| 3 | greedy_coverage | dependence_adjusted | 20% | +1.3 [-1.2, +7.1] | -0.6 [-0.9, -0.3] | no |
| 3 | greedy_coverage | discipline_competence | 32% | +0.9 [-5.1, +7.3] | -0.1 [-0.4, +0.3] | no |
| 3 | greedy_coverage | stacked_discipline | 33% | +0.9 [-5.1, +7.3] | -0.1 [-0.5, +0.2] | no |
| 3 | greedy_coverage | stacked_logistic | 20% | +1.3 [-1.2, +7.1] | -0.6 [-0.9, -0.3] | no |
| 3 | greedy_coverage | subject_competence | 34% | +0.9 [-6.1, +7.0] | -0.2 [-0.5, +0.2] | no |
| 5 | — | none | | | | |
| 8 | — | none | | | | |

### Best overall combination vs top-k + plurality

| k | best (selector, aggregator) | accuracy | overall gap | worst-group gap (BCa) |
|---|---|---|---|---|
| 2 | greedy_coverage + discipline_competence | 0.881 | +0.7 [+0.4, +0.9] | +0.3 [-7.7, +6.3] |
| 3 | topk_accuracy + stacked_discipline | 0.884 | +0.3 [+0.0, +0.5] | +0.5 [-6.3, +5.2] |
| 5 | topk_accuracy + stacked_discipline | 0.887 | +0.3 [+0.1, +0.5] | +0.5 [-4.1, +3.5] |
| 8 | topk_accuracy + stacked_discipline | 0.891 | +0.4 [+0.2, +0.6] | +0.8 [-4.2, +4.7] |

## LLMRouterBench small pool (20 open 7–9B models, 18 datasets)

### Accuracy overall / worst-group / worst-5, and suppression recovery vs plurality (mean of 5 seeds)


**k = 2** (oracle coverage: topk_accuracy 0.789, greedy_coverage 0.789, pairwise_diverse 0.767, kpes2 0.759)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.718 / 0.370 / 0.521 | 0.718 / 0.370 / 0.521 | 0.715 / 0.370 / 0.517 | 0.683 / 0.358 / 0.454 |
| acc_weighted | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.715 / 0.370 / 0.517; rec 0% / brk 0.0% | 0.683 / 0.358 / 0.454; rec 0% / brk 0.0% |
| subject_competence | 0.724 / 0.370 / 0.524; rec 41% / brk 3.3% | 0.724 / 0.370 / 0.524; rec 41% / brk 3.3% | 0.714 / 0.370 / 0.513; rec 4% / brk 0.5% | 0.700 / 0.358 / 0.508; rec 39% / brk 1.8% |
| discipline_competence | 0.717 / 0.370 / 0.521; rec 11% / brk 1.3% | 0.717 / 0.370 / 0.521; rec 11% / brk 1.3% | 0.715 / 0.370 / 0.517; rec 0% / brk 0.0% | 0.683 / 0.358 / 0.454; rec 0% / brk 0.0% |
| dawid_skene | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.715 / 0.370 / 0.517; rec 0% / brk 0.0% | 0.683 / 0.358 / 0.454; rec 0% / brk 0.0% |
| dependence_adjusted | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.715 / 0.370 / 0.517; rec 0% / brk 0.0% | 0.683 / 0.358 / 0.454; rec 0% / brk 0.0% |
| stacked_logistic | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.714 / 0.370 / 0.517; rec 0% / brk 0.1% | 0.683 / 0.358 / 0.454; rec 0% / brk 0.0% |
| stacked_discipline | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.718 / 0.370 / 0.521; rec 0% / brk 0.0% | 0.714 / 0.370 / 0.517; rec 0% / brk 0.1% | 0.691 / 0.390 / 0.476; rec 27% / brk 1.8% |

**k = 3** (oracle coverage: topk_accuracy 0.822, greedy_coverage 0.829, pairwise_diverse 0.799, kpes2 0.797)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.720 / 0.368 / 0.461 | 0.723 / 0.380 / 0.527 | 0.698 / 0.353 / 0.507 | 0.686 / 0.381 / 0.464 |
| acc_weighted | 0.720 / 0.368 / 0.461; rec 0% / brk 0.0% | 0.723 / 0.380 / 0.527; rec 0% / brk 0.0% | 0.717 / 0.370 / 0.519; rec 31% / brk 1.8% | 0.689 / 0.371 / 0.458; rec 19% / brk 2.6% |
| subject_competence | 0.733 / 0.370 / 0.529; rec 28% / brk 2.1% | 0.738 / 0.370 / 0.554; rec 43% / brk 4.1% | 0.723 / 0.370 / 0.530; rec 45% / brk 2.9% | 0.709 / 0.364 / 0.515; rec 40% / brk 3.3% |
| discipline_competence | 0.731 / 0.370 / 0.530; rec 24% / brk 1.8% | 0.719 / 0.370 / 0.523; rec 9% / brk 1.9% | 0.717 / 0.370 / 0.519; rec 31% / brk 1.8% | 0.690 / 0.364 / 0.466; rec 22% / brk 3.1% |
| dawid_skene | 0.720 / 0.368 / 0.461; rec 0% / brk 0.0% | 0.723 / 0.380 / 0.527; rec 0% / brk 0.0% | 0.717 / 0.370 / 0.519; rec 31% / brk 1.8% | 0.689 / 0.381 / 0.462; rec 9% / brk 1.0% |
| dependence_adjusted | 0.720 / 0.368 / 0.461; rec 0% / brk 0.0% | 0.718 / 0.370 / 0.521; rec 14% / brk 2.7% | 0.717 / 0.370 / 0.519; rec 31% / brk 1.8% | 0.687 / 0.364 / 0.454; rec 21% / brk 3.2% |
| stacked_logistic | 0.720 / 0.368 / 0.461; rec 1% / brk 0.1% | 0.723 / 0.378 / 0.524; rec 3% / brk 0.5% | 0.716 / 0.370 / 0.517; rec 31% / brk 1.9% | 0.689 / 0.371 / 0.458; rec 19% / brk 2.6% |
| stacked_discipline | 0.720 / 0.365 / 0.463; rec 6% / brk 0.8% | 0.719 / 0.380 / 0.527; rec 6% / brk 1.4% | 0.721 / 0.370 / 0.525; rec 47% / brk 3.4% | 0.696 / 0.384 / 0.486; rec 24% / brk 2.5% |

**k = 5** (oracle coverage: topk_accuracy 0.855, greedy_coverage 0.864, pairwise_diverse 0.823, kpes2 0.845)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.723 / 0.317 / 0.440 | 0.717 / 0.335 / 0.461 | 0.692 / 0.344 / 0.461 | 0.693 / 0.330 / 0.451 |
| acc_weighted | 0.724 / 0.335 / 0.449; rec 3% / brk 0.2% | 0.718 / 0.333 / 0.459; rec 6% / brk 1.1% | 0.717 / 0.370 / 0.517; rec 33% / brk 2.7% | 0.698 / 0.332 / 0.453; rec 8% / brk 1.3% |
| subject_competence | 0.743 / 0.370 / 0.531; rec 27% / brk 2.1% | 0.746 / 0.370 / 0.563; rec 34% / brk 2.9% | 0.721 / 0.370 / 0.524; rec 36% / brk 2.7% | 0.718 / 0.361 / 0.522; rec 32% / brk 3.4% |
| discipline_competence | 0.733 / 0.370 / 0.516; rec 23% / brk 2.7% | 0.728 / 0.370 / 0.530; rec 24% / brk 3.5% | 0.716 / 0.370 / 0.518; rec 33% / brk 2.8% | 0.705 / 0.365 / 0.495; rec 26% / brk 4.2% |
| dawid_skene | 0.724 / 0.336 / 0.449; rec 3% / brk 0.3% | 0.717 / 0.339 / 0.462; rec 3% / brk 0.6% | 0.714 / 0.371 / 0.509; rec 30% / brk 2.5% | 0.695 / 0.326 / 0.448; rec 4% / brk 0.7% |
| dependence_adjusted | 0.724 / 0.363 / 0.484; rec 17% / brk 2.9% | 0.722 / 0.368 / 0.510; rec 22% / brk 4.0% | 0.717 / 0.370 / 0.518; rec 33% / brk 2.7% | 0.689 / 0.319 / 0.444; rec 19% / brk 4.9% |
| stacked_logistic | 0.727 / 0.367 / 0.471; rec 14% / brk 1.9% | 0.717 / 0.332 / 0.459; rec 11% / brk 2.3% | 0.716 / 0.370 / 0.517; rec 33% / brk 2.9% | 0.704 / 0.366 / 0.476; rec 19% / brk 2.7% |
| stacked_discipline | 0.730 / 0.371 / 0.493; rec 24% / brk 3.3% | 0.724 / 0.381 / 0.504; rec 18% / brk 2.8% | 0.719 / 0.370 / 0.523; rec 37% / brk 3.1% | 0.709 / 0.409 / 0.519; rec 27% / brk 3.7% |

**k = 8** (oracle coverage: topk_accuracy 0.886, greedy_coverage 0.890, pairwise_diverse 0.866, kpes2 0.879)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.729 / 0.279 / 0.434 | 0.721 / 0.299 / 0.440 | 0.700 / 0.333 / 0.426 | 0.692 / 0.318 / 0.422 |
| acc_weighted | 0.730 / 0.302 / 0.441; rec 3% / brk 0.5% | 0.725 / 0.322 / 0.448; rec 7% / brk 1.0% | 0.716 / 0.366 / 0.468; rec 17% / brk 1.7% | 0.699 / 0.283 / 0.426; rec 10% / brk 1.5% |
| subject_competence | 0.748 / 0.370 / 0.550; rec 27% / brk 3.2% | 0.754 / 0.370 / 0.562; rec 30% / brk 2.6% | 0.726 / 0.370 / 0.526; rec 32% / brk 4.0% | 0.731 / 0.363 / 0.545; rec 35% / brk 3.8% |
| discipline_competence | 0.741 / 0.370 / 0.523; rec 21% / brk 2.8% | 0.735 / 0.370 / 0.517; rec 23% / brk 3.4% | 0.726 / 0.370 / 0.527; rec 32% / brk 3.9% | 0.716 / 0.363 / 0.511; rec 31% / brk 5.0% |
| dawid_skene | 0.730 / 0.302 / 0.439; rec 2% / brk 0.4% | 0.723 / 0.323 / 0.446; rec 4% / brk 0.7% | 0.705 / 0.336 / 0.428; rec 7% / brk 0.9% | 0.696 / 0.339 / 0.435; rec 5% / brk 0.6% |
| dependence_adjusted | 0.724 / 0.368 / 0.470; rec 15% / brk 3.8% | 0.725 / 0.364 / 0.471; rec 15% / brk 3.1% | 0.719 / 0.370 / 0.522; rec 33% / brk 5.1% | 0.694 / 0.260 / 0.417; rec 21% / brk 5.5% |
| stacked_logistic | 0.728 / 0.351 / 0.455; rec 14% / brk 3.2% | 0.725 / 0.357 / 0.470; rec 17% / brk 3.5% | 0.722 / 0.381 / 0.527; rec 34% / brk 4.8% | 0.711 / 0.350 / 0.479; rec 26% / brk 4.1% |
| stacked_discipline | 0.732 / 0.381 / 0.501; rec 27% / brk 5.4% | 0.725 / 0.374 / 0.482; rec 20% / brk 4.2% | 0.724 / 0.381 / 0.519; rec 33% / brk 4.4% | 0.717 / 0.409 / 0.520; rec 31% / brk 4.7% |

### Decomposition with plurality: top-k minus selector (pp)

| k | selector | acc gap (top-k − sel) | Δ unavailable (sel − top-k) | Δ suppressed (sel − top-k) | suppression share of sel error |
|---|---|---|---|---|---|
| 2 | greedy_coverage | +0.0 | +0.0 | +0.0 | 25% |
| 2 | pairwise_diverse | +0.3 | +2.2 | -1.8 | 18% |
| 2 | kpes2 | +3.5 | +3.0 | +0.6 | 24% |
| 3 | greedy_coverage | -0.3 | -0.7 | +0.4 | 38% |
| 3 | pairwise_diverse | +2.2 | +2.4 | -0.2 | 33% |
| 3 | kpes2 | +3.4 | +2.5 | +0.9 | 35% |
| 5 | greedy_coverage | +0.6 | -0.9 | +1.5 | 52% |
| 5 | pairwise_diverse | +3.0 | +3.2 | -0.2 | 42% |
| 5 | kpes2 | +2.9 | +1.0 | +1.9 | 49% |
| 8 | greedy_coverage | +0.8 | -0.4 | +1.1 | 61% |
| 8 | pairwise_diverse | +2.9 | +2.1 | +0.8 | 55% |
| 8 | kpes2 | +3.7 | +0.7 | +2.9 | 61% |

### O6 candidates that pass on point estimates (coverage/diversity selector + non-plurality aggregator)

| k | selector | aggregator | recovered | worst-acc gap vs top-k+plurality (BCa) | overall gap | passes with CIs |
|---|---|---|---|---|---|---|
| 2 | — | none | | | | |
| 3 | greedy_coverage | dependence_adjusted | 14% | +0.1 [-2.0, +1.2] | -0.1 [-0.5, +0.3] | no |
| 3 | greedy_coverage | subject_competence | 43% | +0.1 [-2.0, +1.2] | +1.9 [+1.4, +2.3] | no |
| 3 | pairwise_diverse | acc_weighted | 31% | +0.1 [-2.0, +1.2] | -0.3 [-0.7, +0.1] | no |
| 3 | pairwise_diverse | dawid_skene | 31% | +0.1 [-2.0, +1.2] | -0.3 [-0.7, +0.1] | no |
| 3 | pairwise_diverse | dependence_adjusted | 31% | +0.1 [-2.0, +1.2] | -0.3 [-0.7, +0.1] | no |
| 3 | pairwise_diverse | discipline_competence | 31% | +0.1 [-2.0, +1.2] | -0.3 [-0.7, +0.1] | no |
| 3 | pairwise_diverse | stacked_discipline | 47% | +0.1 [-4.4, +1.3] | +0.1 [-0.3, +0.6] | no |
| 3 | pairwise_diverse | stacked_logistic | 31% | +0.1 [-2.0, +1.2] | -0.4 [-0.8, +0.0] | no |
| 3 | pairwise_diverse | subject_competence | 45% | +0.1 [-2.0, +1.2] | +0.3 [-0.1, +0.7] | no |
| 5 | greedy_coverage | dependence_adjusted | 22% | +5.1 [+0.0, +8.8] | -0.1 [-0.5, +0.3] | yes |
| 5 | greedy_coverage | discipline_competence | 24% | +5.3 [-0.2, +8.7] | +0.6 [+0.1, +1.0] | no |
| 5 | greedy_coverage | stacked_discipline | 18% | +6.4 [+1.5, +10.7] | +0.1 [-0.3, +0.5] | yes |
| 5 | greedy_coverage | stacked_logistic | 11% | +1.5 [-2.4, +4.2] | -0.6 [-1.0, -0.2] | no |
| 5 | greedy_coverage | subject_competence | 34% | +5.3 [+0.3, +8.7] | +2.4 [+1.9, +2.8] | yes |
| 5 | pairwise_diverse | acc_weighted | 33% | +5.3 [-0.1, +9.0] | -0.6 [-1.1, -0.1] | no |
| 5 | pairwise_diverse | dawid_skene | 30% | +5.4 [-0.4, +9.0] | -0.9 [-1.4, -0.4] | no |
| 5 | pairwise_diverse | dependence_adjusted | 33% | +5.3 [-0.1, +9.0] | -0.6 [-1.1, -0.1] | no |
| 5 | pairwise_diverse | discipline_competence | 33% | +5.3 [-0.1, +9.0] | -0.6 [-1.1, -0.2] | no |
| 5 | pairwise_diverse | stacked_discipline | 37% | +5.3 [-0.1, +9.0] | -0.4 [-0.9, +0.0] | no |
| 5 | pairwise_diverse | stacked_logistic | 33% | +5.3 [-0.1, +9.0] | -0.7 [-1.2, -0.2] | no |
| 5 | pairwise_diverse | subject_competence | 36% | +5.3 [-0.1, +9.0] | -0.2 [-0.6, +0.2] | no |
| 8 | greedy_coverage | dependence_adjusted | 15% | +8.5 [+4.7, +13.6] | -0.4 [-0.8, -0.0] | yes |
| 8 | greedy_coverage | discipline_competence | 23% | +9.1 [+3.3, +13.7] | +0.7 [+0.2, +1.1] | yes |
| 8 | greedy_coverage | stacked_discipline | 20% | +9.5 [+5.7, +15.2] | -0.4 [-0.8, +0.0] | yes |
| 8 | greedy_coverage | stacked_logistic | 17% | +7.8 [+3.3, +12.4] | -0.4 [-0.8, -0.0] | yes |
| 8 | greedy_coverage | subject_competence | 30% | +9.1 [+2.1, +13.6] | +2.5 [+2.1, +2.9] | yes |
| 8 | pairwise_diverse | dependence_adjusted | 33% | +9.1 [+2.1, +13.6] | -1.0 [-1.5, -0.5] | no |
| 8 | pairwise_diverse | discipline_competence | 32% | +9.1 [+2.1, +13.6] | -0.3 [-0.8, +0.2] | yes |
| 8 | pairwise_diverse | stacked_discipline | 33% | +10.3 [+4.9, +14.8] | -0.5 [-1.0, +0.0] | yes |
| 8 | pairwise_diverse | stacked_logistic | 34% | +10.3 [+3.8, +15.0] | -0.6 [-1.1, -0.1] | no |
| 8 | pairwise_diverse | subject_competence | 32% | +9.1 [+2.1, +13.7] | -0.3 [-0.8, +0.2] | yes |

### Best overall combination vs top-k + plurality

| k | best (selector, aggregator) | accuracy | overall gap | worst-group gap (BCa) |
|---|---|---|---|---|
| 2 | topk_accuracy + subject_competence | 0.724 | +0.5 [+0.1, +0.9] | +0.0 [+0.0, +0.4] |
| 3 | greedy_coverage + subject_competence | 0.738 | +1.9 [+1.4, +2.3] | +0.1 [-2.0, +1.2] |
| 5 | greedy_coverage + subject_competence | 0.746 | +2.4 [+1.9, +2.8] | +5.3 [+0.3, +8.7] |
| 8 | greedy_coverage + subject_competence | 0.754 | +2.5 [+2.1, +2.9] | +9.1 [+2.1, +13.6] |

## LLMRouterBench flagship pool (12 frontier models, 8 datasets)

### Accuracy overall / worst-group / worst-5, and suppression recovery vs plurality (mean of 5 seeds)


**k = 2** (oracle coverage: topk_accuracy 0.693, greedy_coverage 0.690, pairwise_diverse 0.690, kpes2 0.693)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.591 / 0.269 / 0.580 | 0.591 / 0.269 / 0.581 | 0.591 / 0.269 / 0.581 | 0.591 / 0.269 / 0.580 |
| acc_weighted | 0.591 / 0.269 / 0.580; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.580; rec 0% / brk 0.0% |
| subject_competence | 0.616 / 0.269 / 0.591; rec 67% / brk 7.3% | 0.616 / 0.269 / 0.595; rec 84% / brk 9.8% | 0.616 / 0.269 / 0.595; rec 84% / brk 9.8% | 0.616 / 0.269 / 0.591; rec 67% / brk 7.3% |
| discipline_competence | 0.604 / 0.222 / 0.576; rec 97% / brk 14.5% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.604 / 0.222 / 0.576; rec 97% / brk 14.5% |
| dawid_skene | 0.591 / 0.269 / 0.580; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.580; rec 0% / brk 0.0% |
| dependence_adjusted | 0.591 / 0.269 / 0.580; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.580; rec 0% / brk 0.0% |
| stacked_logistic | 0.601 / 0.222 / 0.508; rec 100% / brk 15.7% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.601 / 0.222 / 0.508; rec 100% / brk 15.7% |
| stacked_discipline | 0.604 / 0.222 / 0.576; rec 100% / brk 15.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 0% / brk 0.0% | 0.604 / 0.222 / 0.576; rec 100% / brk 15.0% |

**k = 3** (oracle coverage: topk_accuracy 0.747, greedy_coverage 0.747, pairwise_diverse 0.704, kpes2 0.711)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.606 / 0.243 / 0.586 | 0.606 / 0.243 / 0.586 | 0.539 / 0.218 / 0.538 | 0.566 / 0.250 / 0.566 |
| acc_weighted | 0.606 / 0.243 / 0.586; rec 0% / brk 0.0% | 0.606 / 0.243 / 0.586; rec 0% / brk 0.0% | 0.539 / 0.218 / 0.538; rec 0% / brk 0.0% | 0.566 / 0.250 / 0.566; rec 0% / brk 0.0% |
| subject_competence | 0.614 / 0.269 / 0.592; rec 29% / brk 5.6% | 0.614 / 0.269 / 0.592; rec 29% / brk 5.6% | 0.615 / 0.269 / 0.595; rec 54% / brk 2.6% | 0.616 / 0.269 / 0.596; rec 43% / brk 2.2% |
| discipline_competence | 0.602 / 0.212 / 0.578; rec 13% / brk 3.8% | 0.602 / 0.212 / 0.578; rec 13% / brk 3.8% | 0.591 / 0.269 / 0.581; rec 39% / brk 2.3% | 0.604 / 0.222 / 0.576; rec 55% / brk 7.2% |
| dawid_skene | 0.606 / 0.243 / 0.586; rec 0% / brk 0.0% | 0.606 / 0.243 / 0.586; rec 0% / brk 0.0% | 0.591 / 0.269 / 0.581; rec 39% / brk 2.3% | 0.566 / 0.250 / 0.566; rec 0% / brk 0.0% |
| dependence_adjusted | 0.591 / 0.269 / 0.580; rec 21% / brk 7.4% | 0.591 / 0.269 / 0.580; rec 21% / brk 7.4% | 0.591 / 0.269 / 0.581; rec 39% / brk 2.3% | 0.591 / 0.269 / 0.580; rec 31% / brk 3.6% |
| stacked_logistic | 0.602 / 0.231 / 0.545; rec 9% / brk 2.8% | 0.602 / 0.231 / 0.545; rec 9% / brk 2.8% | 0.637 / 0.252 / 0.562; rec 83% / brk 7.5% | 0.625 / 0.241 / 0.517; rec 88% / brk 12.0% |
| stacked_discipline | 0.602 / 0.212 / 0.579; rec 15% / brk 4.3% | 0.602 / 0.212 / 0.579; rec 15% / brk 4.3% | 0.638 / 0.252 / 0.569; rec 84% / brk 7.5% | 0.629 / 0.241 / 0.588; rec 88% / brk 11.4% |

**k = 5** (oracle coverage: topk_accuracy 0.771, greedy_coverage 0.770, pairwise_diverse 0.763, kpes2 0.740)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.567 / 0.206 / 0.561 | 0.568 / 0.204 / 0.558 | 0.537 / 0.195 / 0.544 | 0.532 / 0.235 / 0.543 |
| acc_weighted | 0.580 / 0.208 / 0.568; rec 8% / brk 0.7% | 0.581 / 0.206 / 0.567; rec 8% / brk 0.7% | 0.596 / 0.211 / 0.575; rec 28% / brk 1.0% | 0.562 / 0.245 / 0.558; rec 16% / brk 0.7% |
| subject_competence | 0.614 / 0.269 / 0.595; rec 37% / brk 5.2% | 0.614 / 0.269 / 0.592; rec 37% / brk 5.2% | 0.615 / 0.269 / 0.592; rec 43% / brk 3.7% | 0.615 / 0.269 / 0.592; rec 47% / brk 2.9% |
| discipline_competence | 0.602 / 0.212 / 0.577; rec 28% / brk 4.1% | 0.602 / 0.212 / 0.577; rec 28% / brk 4.1% | 0.602 / 0.212 / 0.579; rec 37% / brk 3.6% | 0.604 / 0.222 / 0.575; rec 53% / brk 7.3% |
| dawid_skene | 0.568 / 0.207 / 0.561; rec 1% / brk 0.1% | 0.573 / 0.205 / 0.563; rec 3% / brk 0.2% | 0.598 / 0.201 / 0.576; rec 30% / brk 1.1% | 0.561 / 0.237 / 0.559; rec 15% / brk 0.5% |
| dependence_adjusted | 0.596 / 0.259 / 0.582; rec 29% / brk 5.4% | 0.600 / 0.253 / 0.584; rec 28% / brk 4.3% | 0.606 / 0.243 / 0.586; rec 35% / brk 1.7% | 0.591 / 0.269 / 0.580; rec 39% / brk 4.1% |
| stacked_logistic | 0.607 / 0.229 / 0.535; rec 36% / brk 6.0% | 0.607 / 0.234 / 0.550; rec 35% / brk 5.5% | 0.636 / 0.258 / 0.565; rec 57% / brk 5.8% | 0.623 / 0.244 / 0.516; rec 73% / brk 11.5% |
| stacked_discipline | 0.608 / 0.218 / 0.581; rec 36% / brk 5.7% | 0.607 / 0.221 / 0.584; rec 35% / brk 5.8% | 0.637 / 0.239 / 0.606; rec 58% / brk 6.0% | 0.627 / 0.246 / 0.585; rec 73% / brk 10.7% |

**k = 8** (oracle coverage: topk_accuracy 0.789, greedy_coverage 0.792, pairwise_diverse 0.790, kpes2 0.787)

| aggregator | topk_accuracy | greedy_coverage | pairwise_diverse | kpes2 |
|---|---|---|---|---|
| plurality | 0.540 / 0.180 / 0.534 | 0.540 / 0.181 / 0.535 | 0.522 / 0.161 / 0.512 | 0.524 / 0.179 / 0.526 |
| acc_weighted | 0.550 / 0.188 / 0.543; rec 6% / brk 0.7% | 0.550 / 0.188 / 0.541; rec 6% / brk 0.8% | 0.546 / 0.183 / 0.545; rec 11% / brk 0.8% | 0.542 / 0.194 / 0.536; rec 8% / brk 0.9% |
| subject_competence | 0.613 / 0.269 / 0.591; rec 41% / brk 5.3% | 0.613 / 0.269 / 0.591; rec 40% / brk 5.3% | 0.614 / 0.269 / 0.587; rec 43% / brk 4.3% | 0.613 / 0.269 / 0.591; rec 43% / brk 4.7% |
| discipline_competence | 0.602 / 0.212 / 0.572; rec 33% / brk 3.8% | 0.602 / 0.212 / 0.577; rec 33% / brk 3.8% | 0.602 / 0.212 / 0.577; rec 36% / brk 3.2% | 0.602 / 0.214 / 0.579; rec 38% / brk 4.2% |
| dawid_skene | 0.549 / 0.176 / 0.539; rec 5% / brk 0.7% | 0.549 / 0.180 / 0.541; rec 5% / brk 0.8% | 0.557 / 0.160 / 0.536; rec 15% / brk 1.1% | 0.543 / 0.180 / 0.536; rec 9% / brk 0.8% |
| dependence_adjusted | 0.606 / 0.243 / 0.586; rec 32% / brk 2.5% | 0.606 / 0.242 / 0.586; rec 32% / brk 2.6% | 0.605 / 0.237 / 0.585; rec 36% / brk 2.3% | 0.604 / 0.244 / 0.583; rec 35% / brk 2.6% |
| stacked_logistic | 0.639 / 0.246 / 0.543; rec 55% / brk 7.1% | 0.640 / 0.256 / 0.552; rec 55% / brk 7.0% | 0.651 / 0.250 / 0.568; rec 60% / brk 6.0% | 0.633 / 0.247 / 0.535; rec 56% / brk 7.3% |
| stacked_discipline | 0.616 / 0.216 / 0.587; rec 43% / brk 5.5% | 0.618 / 0.225 / 0.586; rec 42% / brk 5.4% | 0.646 / 0.231 / 0.609; rec 57% / brk 5.5% | 0.629 / 0.237 / 0.591; rec 51% / brk 5.7% |

### Decomposition with plurality: top-k minus selector (pp)

| k | selector | acc gap (top-k − sel) | Δ unavailable (sel − top-k) | Δ suppressed (sel − top-k) | suppression share of sel error |
|---|---|---|---|---|---|
| 2 | greedy_coverage | -0.0 | +0.3 | -0.3 | 24% |
| 2 | pairwise_diverse | -0.0 | +0.3 | -0.3 | 24% |
| 2 | kpes2 | +0.0 | +0.0 | +0.0 | 25% |
| 3 | greedy_coverage | +0.0 | +0.0 | +0.0 | 36% |
| 3 | pairwise_diverse | +6.8 | +4.2 | +2.6 | 36% |
| 3 | kpes2 | +4.0 | +3.6 | +0.4 | 33% |
| 5 | greedy_coverage | -0.1 | +0.0 | -0.1 | 47% |
| 5 | pairwise_diverse | +3.0 | +0.7 | +2.3 | 49% |
| 5 | kpes2 | +3.5 | +3.1 | +0.4 | 44% |
| 8 | greedy_coverage | +0.0 | -0.2 | +0.2 | 55% |
| 8 | pairwise_diverse | +1.8 | -0.0 | +1.8 | 56% |
| 8 | kpes2 | +1.6 | +0.3 | +1.3 | 55% |

### O6 candidates that pass on point estimates (coverage/diversity selector + non-plurality aggregator)

| k | selector | aggregator | recovered | worst-acc gap vs top-k+plurality (BCa) | overall gap | passes with CIs |
|---|---|---|---|---|---|---|
| 2 | — | none | | | | |
| 3 | greedy_coverage | subject_competence | 29% | +2.5 [+1.7, +3.5] | +0.8 [+0.3, +1.3] | yes |
| 3 | pairwise_diverse | stacked_discipline | 84% | +0.9 [-0.2, +1.8] | +3.2 [+2.6, +3.8] | no |
| 3 | pairwise_diverse | stacked_logistic | 83% | +0.9 [-0.2, +1.8] | +3.1 [+2.5, +3.6] | no |
| 3 | pairwise_diverse | subject_competence | 54% | +2.5 [+1.7, +3.5] | +0.9 [+0.3, +1.5] | yes |
| 5 | greedy_coverage | dependence_adjusted | 28% | +4.6 [+3.6, +6.1] | +3.3 [+2.8, +3.8] | yes |
| 5 | greedy_coverage | discipline_competence | 28% | +0.5 [-1.1, +2.1] | +3.4 [+2.9, +3.9] | no |
| 5 | greedy_coverage | stacked_discipline | 35% | +1.4 [-0.1, +3.1] | +4.0 [+3.4, +4.6] | no |
| 5 | greedy_coverage | stacked_logistic | 35% | +2.7 [+1.1, +4.1] | +4.0 [+3.4, +4.6] | yes |
| 5 | greedy_coverage | subject_competence | 37% | +6.2 [+4.9, +7.8] | +4.6 [+4.0, +5.2] | yes |
| 5 | pairwise_diverse | acc_weighted | 28% | +0.4 [-0.7, +1.5] | +2.8 [+2.4, +3.3] | no |
| 5 | pairwise_diverse | dependence_adjusted | 35% | +3.7 [+2.5, +4.9] | +3.9 [+3.4, +4.3] | yes |
| 5 | pairwise_diverse | discipline_competence | 37% | +0.5 [-1.1, +2.1] | +3.4 [+2.9, +3.9] | no |
| 5 | pairwise_diverse | stacked_discipline | 58% | +3.3 [+1.7, +4.9] | +6.9 [+6.3, +7.5] | yes |
| 5 | pairwise_diverse | stacked_logistic | 57% | +5.2 [+3.5, +6.9] | +6.9 [+6.2, +7.5] | yes |
| 5 | pairwise_diverse | subject_competence | 43% | +6.2 [+4.9, +7.8] | +4.7 [+4.1, +5.3] | yes |
| 8 | greedy_coverage | dependence_adjusted | 32% | +6.2 [+4.9, +7.6] | +6.6 [+6.1, +7.1] | yes |
| 8 | greedy_coverage | discipline_competence | 33% | +3.2 [+1.6, +4.8] | +6.2 [+5.6, +6.8] | yes |
| 8 | greedy_coverage | stacked_discipline | 42% | +4.5 [+2.9, +6.1] | +7.8 [+7.1, +8.4] | yes |
| 8 | greedy_coverage | stacked_logistic | 55% | +7.7 [+5.9, +9.5] | +10.0 [+9.2, +10.7] | yes |
| 8 | greedy_coverage | subject_competence | 40% | +8.9 [+7.5, +10.5] | +7.3 [+6.6, +7.9] | yes |
| 8 | pairwise_diverse | acc_weighted | 11% | +0.4 [-0.6, +1.3] | +0.6 [+0.2, +1.0] | no |
| 8 | pairwise_diverse | dependence_adjusted | 36% | +5.8 [+4.4, +7.2] | +6.5 [+6.0, +7.0] | yes |
| 8 | pairwise_diverse | discipline_competence | 36% | +3.2 [+1.6, +4.8] | +6.2 [+5.6, +6.7] | yes |
| 8 | pairwise_diverse | stacked_discipline | 57% | +5.1 [+3.8, +6.7] | +10.7 [+10.0, +11.3] | yes |
| 8 | pairwise_diverse | stacked_logistic | 60% | +7.0 [+5.5, +8.8] | +11.1 [+10.4, +11.7] | yes |
| 8 | pairwise_diverse | subject_competence | 43% | +8.9 [+7.5, +10.5] | +7.4 [+6.7, +8.0] | yes |

### Best overall combination vs top-k + plurality

| k | best (selector, aggregator) | accuracy | overall gap | worst-group gap (BCa) |
|---|---|---|---|---|
| 2 | greedy_coverage + subject_competence | 0.616 | +2.6 [+1.9, +3.2] | +0.0 [+0.0, +0.0] |
| 3 | pairwise_diverse + stacked_discipline | 0.638 | +3.2 [+2.6, +3.8] | +0.9 [-0.2, +1.8] |
| 5 | pairwise_diverse + stacked_discipline | 0.637 | +6.9 [+6.3, +7.5] | +3.3 [+1.7, +4.9] |
| 8 | pairwise_diverse + stacked_logistic | 0.651 | +11.1 [+10.4, +11.7] | +7.0 [+5.5, +8.8] |
