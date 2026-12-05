# External pre-submission audit (received 2026-12-04, repo state 1dcb25d)

Independent editorial assessment, static inspection only (the auditor did not run tests or experiments). All numbers below are the auditor's claims until the status column says verified. Ratings: current 7.8/10, achievable 8.8/10; simulated ARR 3.33/5.

## Core diagnosis
Claim 1 (correct minority answers are discarded) is well supported. Claim 2 (ensembling discards *reliable* specialist knowledge, not incidental correctness) and Claim 3 (aggregation distorts cultural knowledge directionally) are not yet established. Move the paper from Claim 1 to Claim 2 and a scoped Claim 3. Do not spend more effort on minimax selectors.

## Audit register
| ID | Concern | Sev | Action | Status |
|---|---|---|---|---|
| A01 | Decomposition is an oracle-gap identity | Critical | Report coverage C, retention R=A/C, conditional suppression (C-A)/C, suppression share; exact attribution dA = Rbar dC + Cbar dR (e13) | open |
| A02 | Overlap with Kim 2025/2026 (x3), Wright 2026, Zhang 2026, Ram 2026 | Critical | reports/novelty_matrix.md; reproduce the Kim diagnostic on our pools | Kim reproduced (e17); Ram 2026 = Tang et al. ACL 2026 context compression, not ensemble work |
| A03 | Correct answer is not knowledge | Critical | E14: 12 presentations (4 option rotations x 3 paraphrases), reliable singleton (>=10/12 vs others <=4/12) | open |
| A04 | Suppression is not homogenization | Critical | E15: cultural distortion matrix with four controls | open |
| A05 | BLEnD pool underpowered | High | New frozen study (separate from the failed original); SemEval BLEnD extension; keep original result | open |
| A06 | MCQ/position/protocol confounds; English only | High | E16 cross-lingual and free-form | open |
| A07 | Suppression increase may be mechanical | High | E17 marginal contribution, cohort table, duplication stress test | open |
| A08 | Worst-group statistic unstable | High | Report macro, min, lower quartile, calibration-fixed weakest groups; simultaneous intervals | open |
| A09 | Baselines are adaptations | High | Faithful competitor reproduction, factorial selector x decoder | open |
| A10 | Code candidate voting weak | High | Separate tie-break failure from consensus | open |
| A11 | Calibration/model-selection uncertainty | High | Nested validation, family-blocked checks | open |
| A12 | Group labels unavailable at deployment | High | Oracle / inferred / group-blind | open |
| A13 | Cost comparison only plurality | Med-high | Add routing, repeated sampling, cascade, judge | open |
| A14 | Data loading edge cases | Med-high | Fail-closed validation, property tests | in progress |
| A15 | Preregistration chronology | Med-high | Deviation log | open |
| A16 | Raw outputs not released | Med-high | Release logits/predictions if licences permit | open |
| A17 | Higher-order analysis distracts | Medium | Demote E1/E3 to appendix | open |
| A18 | Too many contributions | Medium | Three RQs: availability, retention, distortion | open |
| A19 | Outdated bibliography metadata | Medium | Wright et al. now EMNLP 2026; CulturalBench ACL 2025 | open |
| A20 | ARR formatting, Limitations, ethics | High | Separate Limitations section, ethics, checklist, 8-page main body | open |

## Implementation findings (static)
C01 weighted_vote returns code 0 (not an abstention) when no valid candidate. C02 covered() uses raw correctness, not valid-and-selectable correctness; use three-stage accounting 1-A = (1-C_raw)+(C_raw-C_elig)+(C_elig-A). C03 HELM gold reconstructed from first correct model (unknown when none correct). C04 LRB loader: recursive glob, first-model score check, index alignment, missing score = wrong, complete-case intersection; emit reports/data_integrity_audit.json. C05 BLEnD letter-token check does not verify the continuation after the rendered prefix and does not fail; pin revisions in from_pretrained; verify cached outputs. C06 stacker target is any-correct, evaluation is representative-scored. C07 group-aware methods assume known group. C08 empty-group semantics inconsistent (group_means floors denominator).

## Experiments proposed (priority order)
WP0 fixes; WP1 coverage-retention attribution (e13); WP2 literature reproduction; WP3 expanded frozen BLEnD/SemEval pool; WP4 E14 reliable specialist knowledge (~600 questions x 8 models x 12 presentations, clustered by template); WP5 E15 cultural distortion; WP6 E16 multilingual/short answer (human annotators or explicitly model-judged); WP7 retention-aware aggregation (family-balanced vote, semantic judge, equal cost); WP8 cost-matched. Avoid WP10 minimax work. Effort split 70% mechanism/novelty, 20% verification, 10% writing.

## Decision tree (negative results allowed)
E14 yes and aggregation suppresses it: main contribution. E14 yes but only unstable answers lost: reframe. E14 no: reframe around oracle coverage as an unreliable diversity metric. E15 yes: aggregation-induced cultural distortion paper; no: report that suppression is not homogenization. E19 mitigation: add only if gains survive matched cost and group-level controls.

## Wording to qualify
"Suppression grows with ensemble size" must name absolute, conditional or share. "Present but discarded" -> available but not selected. "Confined to MMLU" -> criterion met on MMLU, not in other evaluated pools. "Homogenization" -> directional cultural distortion only if directly measured. "Stable specialist knowledge" -> reliable production under the stated perturbation protocol. Cost claims limited to the evaluated plurality ensembles and recorded prices.

## Proposed targets for any mitigation (research thresholds, not ACL standards)
Reliable suppression down >=20% relative; overall accuracy non-inferior within 1 pp; lower-quartile cultural accuracy not worse; paired interval supports benefit; two benchmark populations; cost matched or reported.

## Verification log (our runs, 2026-12-04)
- C01 confirmed in code (weighted_vote returned code 0 on all-invalid rows); fixed to return -1 (abstention). No benchmark has a row without a valid member answer among the top 8 or all members, so reported numbers are unchanged. Tests: `tests/test_wp0_invariants.py`.
- C02 confirmed in code; `covered_eligible` and `three_stage` added. Raw minus eligible coverage is 0 on HELM MMLU, flagship and CulturalBench and at most 0.09 points on LRB small (all 20 models), so no suppression result is parser-driven.
- A01 numbers re-derived by `experiments/e13_coverage_retention_attribution.py` (micro, top-k, k=8): conditional suppression 7.5% HELM, 17.8% LRB small, 31.8% LRB flagship, 7.6% CulturalBench (auditor: 7.4/17.8/31.6/7.6). Suppression share of error 63.1/58.2/54.4/82.1%. The share ranking and the conditional-rate ranking disagree (CulturalBench highest share, lowest conditional rate), so the paper must report both. Macro-over-group values differ (flagship 19.0% conditional) because dataset sizes differ.
- Selector contrast attribution (macro, greedy minus top-k, k=8): HELM MMLU dC +2.1, dA -3.3 = acquisition +1.9 + retention -5.2; CulturalBench dC +0.2, dA -0.1; LRB flagship all about 0. The MMLU accuracy loss is entirely a retention loss.
- BLEnD singleton diagnostics verified in `e12_blend_analysis_test_primary.json`: top-k 664 singletons (228 high-confidence, 70 low-probability), greedy 705 (107, 121); 139 of 555 suppressed items won by a US/UK-tagged option (macro .244 vs .184). New: by gold letter the excess is concentrated at gold A (.311 vs .178) and B (.290 vs .196) and absent at C (.183 vs .171), so a position confound cannot be excluded (options alphabetical); E15 must randomise option order.
- A19: CulturalBench bib updated to ACL 2025 (pages 25663-25701, doi 10.18653/v1/2025.acl-long.1247). Wright et al. EMNLP 2026 venue NOT verifiable by web search (arXiv 2510.04226 v6, Jan 2026 only); kept as arXiv.

## Loader defect found while doing C04 (our own audit, 2026-12-04)
`scripts/data_integrity_audit.py` (output `reports/data_integrity_audit.json`) found that in LLMRouterBench `simpleqa` the `prediction` field is the grader's verdict letter (A correct / B incorrect / C not attempted), not the model's answer (the answer is in `raw_output`). The loader voted over these letters, so on the flagship pool, where simpleqa is 4,326 of 11,318 questions (38%), "plurality" and "suppression" on that dataset were measured over grader labels, which is not answer voting. The small pool has no simpleqa. No other retained dataset has this property (checked prediction vocabularies of all 18 + 8 retained datasets). Other findings: no pair has multiple source files or duplicate indices; 1 missing score in the retained files (small pool); mbpp has 1 ground-truth text disagreement and hle/test 1 query-text disagreement across models (negligible).
Quick check, 8 most accurate flagship models, plurality: with simpleqa C .793, A .540, suppression share of error 55%, conditional suppression 32%, best single .592; without simpleqa (6,992 questions) C .775, A .631, share 39%, conditional 19%, best single .662. So the flagship "majority of error is suppression" statement did not survive the correction at k=8 (39% < 50%); plurality still trails the best single model (.631 vs .662).
Fix: `load_bench("llmrouterbench_flagship")` now excludes simpleqa (`load_llmrouterbench(exclude_datasets=...)`); the old pool survives as `llmrouterbench_flagship_simpleqa` and the earlier summaries are kept in `experiments/legacy_with_simpleqa/`. All flagship analyses are rerun by `experiments/rerun_flagship_without_simpleqa.sh`; paper numbers are then regenerated and the text rewritten from the new outputs.
