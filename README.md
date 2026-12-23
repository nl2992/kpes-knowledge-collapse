# The Right Answer Was in the Room: Where LLM Ensembles Lose Correct Answers

**Where LLM ensembles lose correct answers: pool absence, selection omission and aggregation suppression** · ACL 2027 long paper, special theme *Homogenization and Knowledge Collapse*

Ensembles of language models are often proposed as a remedy for homogenisation. If models fail differently, a pool should keep knowledge that any single model loses. We trace where ensemble errors come from. Every ensemble error falls into one of three stages.

- **pool absence** means no pool model is right,
- **selection omission** means a pool model is right and none is selected, and
- **aggregation suppression** means a selected model is right and the aggregate answer is wrong.

Everything runs on cached model outputs (HELM MMLU, LLMRouterBench) plus one new CulturalBench run and a preregistered BLEnD run (five small models, GPU scoring; the raw logits are git-ignored, with their SHA-256 hashes in `experiments/blend/`), so the main study reproduces on a CPU. The new-pool MMLU-Pro run (E90) uses nine small models scored on one GPU.

## What we find

| Question | Result | Where |
|---|---|---|
| Where does ensemble error come from? | Suppression is 63%, 58% and 39% of plurality error at k=8 in three pools (79 HELM models; 20 open 7–9B models; 12 frontier models), and 82% on CulturalBench. Normalising answer strings moves it by at most 0.3 points. On a newly evaluated MMLU-Pro pool (nine models) suppression grows from 15.6% to 29.2% of questions between k = 3 and k = 8 while selection omission falls from 15.4% to 1.0%. | paper §4, App. J, `e09_audit_normalisation` |
| Does selecting for coverage help? | On MMLU, greedy coverage raises worst-subject oracle coverage by 9.2 / 15.1 / 17.4 points at k = 3 / 5 / 8, in every leave-one-family-out pool. It lowers voted accuracy, because the added correct answers are outvoted. Restricting coverage to members within 0.03 of the best accuracy (E92) removes the loss on all six benchmarks. Replication tests on LLMRouterBench and CulturalBench are in §8 and App. E. | §5, `e09_fixed_coverage`, `e03_e06_e09_e10` |
| Does group-robust (minimax) selection fix it? | Pairwise diversity remains the stronger selector. The subject a minimax selector protects on calibration is rarely the worst on test. | §5, App. G |
| Does smarter aggregation fix it? | It recovers part of the loss. The best non-plurality aggregators recover up to 38% (small pool) and 36% (frontier pool) of the answers plurality suppresses on top-k ensembles in LLMRouterBench, and up to 41% with other selectors; the net reduction in suppression is at most 12% and 23%. They beat the best single model by 4.0 points in the 20-model small pool, but show no detectable gain over it in the 12-model frontier pool, and not on worst-group accuracy. | §6 |
| Can aggregation tell which minority answers to trust? | Identification is the bottleneck for the signals tested. On INCLUDE (8,900 items, retrospective development analysis) an oracle gate would gain 20.3 points over plurality; the stacker recovers 691 plurality errors and destroys 558 (net +1.49 points, 7.4% of the headroom), and the recovery-versus-destruction AUROC is 0.65 (0.555 on the pairs the stacker overrides). A prospective test on nine unseen languages (E37) gained at most 0.4 points against its 2-point criterion. | §7, `e31_diagnose.py`, `e37_analysis.py` |
| Is there hidden higher-order collective failure? | On MMLU, joint failure sits between a pairwise maximum-entropy model (over-predicts) and a one-factor IRT model (under-predicts). Excess joint failure adds under 0.3 points of R² to plurality accuracy. | App. B |
| Does the reversal replicate on a preregistered cultural benchmark? | On BLEnD (16 countries, five 1.5-4B models, k = 3), greedy coverage raises macro-country oracle coverage by 1.7 points [0.5, 2.8] and leaves plurality accuracy unchanged (+0.0 [-1.1, +1.1]); the preregistered rule (+3 coverage, -1 accuracy) is not met. Suppression is still 15.9% of items (original scoring); under the corrected, tokenisation-consistent scoring it is 15.6% of items (43% of error), and top-k and greedy coverage select the same three models at k = 3, so that contrast is uninformative about selection (`e67_blend_scoring_table.py`). The pool is small and Qwen-heavy. | §8, App. D and E, `reports/blend_preregistration.md`, `e12_blend_analysis.py`, `e67_blend_scoring_table.py` |
| How does suppression vary with capability imbalance? | The share is larger in the imbalanced full CulturalBench pool (89%) than in capability-matched pools (42–68%), and suppression persists in every matched pool. | §8, App. C, `e09_capability_ci` |
| Do ensembles pay for themselves? | On cost-matched comparisons, yes overall and no on the worst dataset. On the 7-dataset frontier pool, ensembles of cheaper models beat the best affordable single model overall by 0.8 to 3.9 points at up to half of gpt-5's cost, but lose on the worst dataset. At gpt-5's own cost the best cheaper ensemble trails it by 7.0 points, and once gpt-5 joins the ensemble it adds 0.1 points. | §6, `e09_cost_paired` |
| Does a diagnosis-guided rule help on a new model pool? | On 5,222 MMLU-Pro items not derived from MMLU, the rule gains 0.72 points over the status quo [0.55, 0.88] and matches calibration-accuracy selection (+0.09 [-0.00, 0.18]). Linear pooling of calibrated member probabilities (E91) adds 0.39 points over plurality on those items and 0.79 on the MMLU-derived items. | App. K, `reports/upgrade_v4/e90_results.md`, `e91_results.md` |
| Does independent human grouping change BLEnD? | Grouping 863 answers by meaning raises plurality accuracy from 37.0% to 39.5% (+2.5 points, interval [-0.5, 6.0]), against 44.0% for the oracle that merges every correct answer. | App. K, `e88_grouping_results.json` |

The paper's Limitations section lists the scope of each analysis. Review history is in [review-stage/](review-stage/).

## Repository map

| Path | Contents |
|---|---|
| [paper/](paper/main.tex) | LaTeX source (ACL template) and compiled `main.pdf`; figures in `paper/figures/` |
| `src/kpes/` | `protocol` (splits, metrics, shared-question bootstrap), `decompose` (unavailable / suppressed), `aggregate`, `dependence`, `irt`, `select/` (baselines, competitors, minimax KPES-2/3) |
| `experiments/` | one script per experiment with a tracked `*_summary.json` next to it; raw per-seed results go to `experiments/results/` (gitignored) |
| `notes/` | per-experiment write-ups (`e01_results.md`, `e02_e05_results.md`, `e08_results.md`) and the literature map |
| `review-stage/` | automated review log and the paper-claims table |
| `reports/` | protocols (frozen before each run), results notes and the final claims register |
| `docs/history/` | the original plan and the early research reviews |
| `logs/` | run logs from the experiments |
| `scripts/` | data fetching and model download helpers |
| [docs/history/PLAN.md](docs/history/PLAN.md) | the original implementation plan, superseded by the paper's decomposition framing |

## Experiment index

| Experiment | Script | Summary |
|---|---|---|
| E1 joint failure vs pairwise / IRT | `e01_higher_order.py`, `e01b_followup.py` | `e01_summary.json` |
| E2 / E4 selection, minimax | `e02_e04_selection.py`, `e04_*.py` | `e02_summary*.json`, `e04_summary*.json` |
| E5 calibration size | `e05_ncal.py` | `e05_summary*.json` |
| E31 identification diagnosis (INCLUDE, retrospective development analysis) | `e31_diagnose.py` | `e31_diagnosis.json`, `e31_pairs.npz` |
| E31b decision-relevant AUROC (overridden pairs .555) | `e31b_decision_auroc.py` | `e31b_decision_auroc.json` |
| E68 regime map, E68A matched pools (v4) | `e68_regime_map.py` | `e68_regime_map.json`, `reports/upgrade_v4/e68_results.md` |
| E69 diagnosis-guided intervention (v4) | `e69_diagnosis_intervention.py` | `e69_diagnosis_intervention*.json`, `reports/upgrade_v4/e69_results.md` |
| E70A semantic re-aggregation (v4) | `e70a_semantic_reaggregation.py` | `e70a_semantic_reaggregation.json`, `reports/upgrade_v4/e70a_results.md` |
| E72 information sets, cached features (v4) | `e72_information_sets.py` | `e72_information_sets.json`, `reports/upgrade_v4/e72_results.md` |
| E74 action table, tournament, incremental value, stage-action map, cost (v4) | `e74_action_table.py`, `e74_analysis.py` | `e74_action_table.json`, `e74_analysis.json`, `reports/upgrade_v4/e74_results.md` |
| E75 calibration-size reliability (v4) | `e75_calibration_size.py` | `e75_calibration_size.json` |
| E76 nested information-set ladder (v4) | `e76_nested_ladder.py` | `e76_nested_ladder.json` |
| E77 regime-model baselines and denominator stress (v4) | `e77_regime_baselines.py` | `e77_regime_baselines.json` |
| E75b separated-sample calibration reliability (v4) | `e75b_calibration_size_separated.py` | `e75b_calibration_size_separated.json` |
| E78 question-disjoint policy evaluation (v4) | `e78_disjoint_policy_eval.py` | `e78_disjoint_policy_eval.json` |
| E79 question and group bootstrap of the tournament (v4) | `e79_question_bootstrap.py` | `e79_question_bootstrap.json` |
| E82 coverage transitions (v4) | `e82_coverage_transition.py` | `e82_coverage_transition.json` |
| E83 collision mechanism (v4) | `e83_collision_mechanism.py` | `e83_collision_mechanism.json` |
| E84 mechanistic regime model (v4) | `e84_mechanistic_regime.py` | `e84_mechanistic_regime.json` |
| E85 question-aware judge (v4) | `e85_question_aware_judge.py`, `e85_analysis.py` | `e85_analysis.json` |
| E86 split audit (v4) | `e86_split_audit.py` | `e86_split_audit.json` |
| E87 model-based equivalence on BLEnD (v4) | `e87_llm_equivalence.py` | `e87_llm_equivalence.json` |
| E88 independent human grouping on BLEnD (v4) | `e88_build_grouping_task.py`, `e88_score_grouping.py` | `e88_grouping_results.json` |
| E89 generative aggregation (v4) | `e89_generative_aggregator.py`, `e89_analysis.py` | `e89_analysis.json` |
| E90 new-pool MMLU-Pro check (v4) | `e90_score.py`, `e90_build_bench.py`, `e90_analysis.py` | `e90_analysis.json` |
| E91 confidence-aware aggregation (v4) | `e91_confidence_aggregation.py` | `e91_confidence_aggregation.json` |
| E92 accuracy-floored coverage selection (v4) | `e92_floored_coverage.py` | `e92_floored_coverage.json` |
| E91b candidate-restricted pooling check (v4) | `e91b_restricted_pooling.py` | `e91b_restricted_pooling.json` |
| E91c question-level bootstrap for E91 pooling (v4) | `e91c_question_bootstrap.py` | `e91c_question_bootstrap.json` |
| E90b MMLU-Pro rerun on items absent from the LRB pools (v4) | `e90b_nonoverlap.py` | `e90b_nonoverlap.json`, `e90_lrb_overlap.json` |
| E92b floor diagnostics (coverage, retention, models replaced) (v4) | `e92b_floor_diagnostics.py` | `e92b_floor_diagnostics.json` |
| E93 chance baseline for suppression and member accuracy of selected sets (post hoc) | `e93_chance_null.py` | `e93_chance_null.json` |
| E81 challenger-generation headroom (v4) | `e81_challenger_headroom.py` | `e81_challenger_headroom.json` |
| E80 wrong-answer collision counterfactual (v4) | `e80_collision_counterfactual.py` | `e80_collision_counterfactual.json`, `reports/upgrade_v4/e80_protocol.md` |
| E37 prospective confirmation of the stacker (nine unseen languages) | `e37_sample.py`, `e37_score.py`, `e37_analysis.py` | `e37_analysis.json` |
| E67 BLEnD error split under original vs corrected scoring | `e67_blend_scoring_table.py` | `e67_blend_scoring_table.json` |
| E12 BLEnD preregistered confirmation | `e12_blend_manifest.py`, `e12_blend_score.py`, `e12_blend_analysis.py` | `e12_blend_analysis_test_primary.json` |
| E7 CulturalBench replication | `e07_culturalbench_codex.py`, `e07_culturalbench_local.py` | `e07_pool_*.json` |
| E8 aggregation | `e08_aggregation.py` | `e08_summary*.json` |
| E3, E6, E9, E10 | `e03_e06_e09_e10.py` | `e03_e06_e09_e10_summary.json` |
| Fixed-procedure coverage | `e09_fixed_coverage.py` | `e09_fixed_coverage.json` |
| Decomposition and normalisation audit | `e09_audit_normalisation.py` | `e09_audit_normalisation.json` |
| Capability controls (+ bootstrap CIs) | `e09_capability.py`, `e09_capability_ci.py` | `e09_capability*.json` |
| Cost-matched ensemble vs single | `e09_cost_paired.py` | `e09_cost_paired.json` |

## Reproduce

```bash
uv sync
uv run pytest
python -I scripts/fetch_data.py llmrouterbench culturalbench    # check sizes first
python -I scripts/fetch_helm_mmlu.py                             # HELM MMLU predictions from the public bucket
uv run python experiments/e02_e04_selection.py --bench helm_mmlu
```

Data lands in `data/raw/` and cached matrices in `data/processed/` (both gitignored). Third-party repos in `external/` are shallow clones, read only. Writing and figure conventions follow [../STYLE.md](../STYLE.md).

## Status

E1, E2, E4, E5, E7, E8 and the 2026-12 additions (E3, E6, E9, E10 proxy, audit, capability controls) and the v4 experiments E68 to E92 are run and written into the manuscript and its appendix. Next steps are execution-based validation of code suppression and a larger fresh-data confirmation with more models and items.

## Environment used for the reported runs
Python 3.13.1, numpy 2.4.2, scipy 1.17.1, pandas 3.0.1, scikit-learn 1.6.1, matplotlib 3.10.8, torch 2.6.0+cu124, transformers 4.57.1 (E14 scoring, one 8 GB GPU, bf16). Model revisions are in `data/raw/blend/e14/*/presentations.meta.json`. Licences of the data and models are listed in `reports/responsible_nlp_checklist.md`; derived BLEnD files are CC BY-SA 4.0.
