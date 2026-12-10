# Novelty audit for KPES-V (WP6.1) — STARTED 2026-12-09, incomplete

Builds on `reports/novelty_matrix.md` (which covers Kim x2, Turkmen MI-greedy, Zhang MoCA, ARBITER, Consensus Trap, Wright, Douven). Everything below is search-snippet level unless marked "full text read".

| Item | Status | Notes |
|---|---|---|
| DFPE (Cohen et al.), Findings of EACL 2026, pp. 5326-5336 (aclanthology.org/2026.findings-eacl.282; arXiv 2501.17479) | snippet only | Training-free: response-embedding fingerprints, DBSCAN clustering for diversity, quantile competence filter, performance-weighted aggregation. Reported +17.1 pp over best single on MMLU-Pro (71.4%); arXiv v2 reports a different MMLU figure, so cite the version carefully. A candidate comparator (selection+weighting); official implementation not yet checked. |
| LLMRouterBench | NOT FOUND by search this tick | Already used as a dataset; need its paper/implementation for the routing baseline. |
| ARBITER and candidate-verification methods | in novelty_matrix (abstract only) | Need full text to determine whether verifier-gated override of plurality exists. |
| Cascades / selective inference / adaptive test-time compute | NOT STARTED | |
| LLM-as-judge / answer-reranking (direct judge baseline) | NOT STARTED | |

## Open requirement
No KPES-V component is yet claimed novel. The likely defensible novelty is narrower than "verification": a recovery-destruction-aware, cost-gated override of plurality evaluated against suppression accounting. Verifying that needs a full-text read of the three closest systems and an official-implementation attempt (WP6.1), not done.
