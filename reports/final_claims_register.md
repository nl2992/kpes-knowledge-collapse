# Final claims register (2026-12-04)
Each row: claim, status, evidence file, scope limit. Status: supported / narrow / not supported / descriptive. Numbers are from the committed JSON.

| # | Claim | Status | Evidence | Scope limit |
|---|---|---|---|---|
| C1 | Suppression is 63%, 58% and 39% of top-k plurality error at k=8 (HELM, LRB small, LRB flagship without SimpleQA); 82% on CulturalBench | supported | `e08_summary_*.json`, `e13_*.json` | cached outputs; SimpleQA excluded because its records hold grader letters |
| C2 | Greedy coverage selection raises worst-subject oracle coverage on MMLU but lowers voted accuracy | supported | `e02/e04` summaries | MMLU pools; does not replicate on LRB or CulturalBench |
| C3 | On top-k ensembles at k=8 the best non-plurality aggregators recover 38% (small) / 36% (flagship) of suppressed answers, gross (net suppression reduction at most 12% / 23%); 41% was a pairwise-diverse ensemble (corrected 2026-12-16); beat best single model by 4.0 points in the small LRB pool, no detectable gain in the flagship pool | supported / null | `e08_summary_*` | flagship null is "no detectable gain", not equivalence |
| C4 | Cost: ensembles of cheaper models beat the best affordable single model by 0.8 and 3.9 points at 0.1x and 0.5x gpt-5 cost; trail gpt-5 by 7.0 points at 1x; +0.1 at 1.1x and above | supported | `e09_cost_paired.json` | flagship pool, 5 splits |
| C5 | BLEnD preregistered reversal rule not met; accuracy equivalent within +-2 points under the frozen scoring convention | supported | `reports/blend_results.md` | 5 small models, k=3; capability spread not ruled out |
| C6 | Reliable singletons: plurality wrong on .622 [.513, .726] of presentations under the preregistered scoring; no held-out analysis (E62) establishes majority plurality failure proper | fragile | `e14_analysis.json`, `reports/e14_results.md` | passes by 1.3 points under frozen scoring; under check-passing rescoring (E14-S) the top-k lower bound is .489 (not supported), greedy passes; singleton membership overlaps only 18 of 26 |
| C7 | Greedy-acquired items rarely have a reliable member (.115 vs .788) | descriptive | same | 26 acquired items |
| C8 | US/UK preference in the suppression tie-break | not supported | same (D=+.010 [-.010, +.029]) | not a claim of absence |
| C9 | Suppression also occurs in narrower capability bands, and the share is larger in the imbalanced full pool (observational comparison; the contribution of imbalance is not isolated) | supported | `e09_capability_ci.json` | CulturalBench pools, different inference protocols |
| C10 | Joint failure sits between pairwise max-entropy and 1-factor IRT predictions | supported | e1 outputs | MMLU |

Not claimed: cultural homogenisation, cross-lingual behaviour, larger models, causal effects of selection, execution-verified code suppression.
Known protocol deviations: `reports/protocol_deviations.md` (D1 token check waived; E14 uses 5 models, not the 8 planned).
