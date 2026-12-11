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

## Update 2026-12-10: confidence-cascade and routing literature (search-snippet level only; papers NOT read in full)
Standard web searches (3). Findings come from result snippets, so every claim below needs a full-text check before it appears in the paper.
- **Confidence cascades are established, so the cascade itself is not a novelty claim.** FrugalGPT-style deferral (Chen et al.), "Language Model Cascades: Token-level uncertainty and beyond" (arXiv 2404.10136), "Revisiting Cascaded Ensembles for Efficient Inference" (2407.02348; reports voting beating the best single model and confidence cascades), C3PO (2511.07396), "Confidence-Driven Multi-Scale Model Selection" (2602.22090; small-to-large on MMLU, 20-40% lower compute), calibrated large/small cascades (2601.07965), Inter-Cascade (2509.22984).
- **Closest multilingual prior work:** C3 (2402.15991), confidence-calibrated model cascade for cross-lingual NLU (confidence distributions differ across languages). Must be cited and contrasted: our contributions are the strong-anchor direction (query small models only when the strong one is uncertain), the recovery/destruction accounting, and the suppression diagnosis, not the cascade.
- **Routing benchmarks:** LLMRouterBench (2601.07206; ACL 2026 Findings) finds many routers perform alike and often fail to beat simple baselines, and that model curation matters; RouterBench (2403.12031). Our result that gating is only modestly better than random querying is consistent with this and should be framed that way, not as a surprise.
- **ARBITER and DFPE:** no results for either name found in this pass (the earlier DFPE-only audit above stands; the ARBITER reference needs a manual check of its exact title).
- **Not found:** any prior work framing minority-answer *suppression vs unavailability* in multi-LLM ensembles on multilingual MCQ. This absence is from three searches, not a systematic review.
- Action for the manuscript: reposition the positive result as "an empirically supported, cost-aware strong-anchor cascade on multilingual MCQ" with the diagnostic decomposition as the main contribution, and run a proper systematic novelty check (including the two papers above plus the Confidence-Driven Multi-Scale Model Selection paper) before submission.
