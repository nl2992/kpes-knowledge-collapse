# Statistical audit (2026-12-17)

## Abstract and headline numbers checked against tracked JSON (all match)
| Claim in paper | Source | Result |
|---|---|---|
| Top-8 plurality suppression share of error: 63% HELM, 58% LRB small, 82% CulturalBench; frontier pool absence 58%, suppression 39% | `experiments/e63_three_way.json` | 63.1, 58.2, 82.1; 57.7, 39.1 |
| HELM omission 55% of top-3 error | `e63_three_way.json` | 54.5% |
| CulturalBench suppression share 56, 77, 82% at k=3, 5, 8 | `e63_three_way.json` | 56, 77, 82 |
| Coverage selection removes 2.0 points of omission and adds 5.4 of suppression (HELM, k=8) | `e63_three_way.json` | -2.02, +5.38 |
| Worst-subject oracle coverage +9.2 / +15.1 / +17.4 at k=3, 5, 8 (greedy); exact +10.7 and +4.4 at k=3, 5 | `experiments/e09_fixed_coverage.json` | 9.2 [1.6, 13.7], 15.1 [5.5, 20.0], 17.4 [8.9, 22.9]; 10.7 [2.2, 15.8], 4.4 [-2.0, 8.6] |
| Non-plurality aggregators recover up to 38% (small) and 36% (frontier) of suppressed answers on top-k; net suppression falls by at most 12% and 23% | `experiments/e08_summary_llmrouterbench*.json` (table, k=8, top-k) | 38.4%, 36.1%; -11.8%, -22.6% |
| Up to 41% with other selectors | `e08_summary_llmrouterbench_flagship.json` (O6) | 41.0% (pairwise-diverse, dependence-adjusted) |
| INCLUDE: 20.3 pp headroom, +691 / -558, net +133 (+1.49 pp), 7.4% of headroom, AUROC .649 | `experiments/e31_diagnosis.json` | 1,807/8,900; 691; 558; 133; .6489 |
| E37 prospective criteria not met | `experiments/e37_analysis.json` | all_criteria_met_both_regimes false |
| BLEnD error split, original vs corrected scoring | `experiments/e67_blend_scoring_table.json` | table in paper Appendix E generated from it |

## Regeneration
- `experiments/make_paper_tables.py` regenerates `paper/tables_appendix.tex` byte-identical (no diff).
- All eight figure scripts (`fig1`, `fig2`, `fig3`, `fig4`, `fig5`, `fig6`, `fig7`, `fig9`) run from the tracked summaries without error; the PDF diffs are rendering metadata.

## Language changes made as a result
- Capability-matched pool results are now described as observational ("imbalance alone does not account for it", not "does not create it") in section 9.2 and Appendix C.

## Not audited in this pass
- Micro versus macro averaging for every table cell; the clustering unit for every bootstrap; overlap of test splits across analyses; non-significance versus equivalence wording outside the passages above. These remain open.
