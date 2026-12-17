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

## Abstract-level check of the three closest cascade papers (2026-12-10; abstracts only, no full text)
- 2407.02348 is titled **"Agreement-Based Cascading for Efficient Inference"** (my earlier note used the snippet title "Revisiting Cascaded Ensembles"; correct this): small-to-large, escalates on ensemble disagreement; claims to surpass the best single model it replaces; cost gains up to 14x lower communication, 2-25x lower per-token price. Not strong-first, no multilingual, no error decomposition stated.
- 2602.22090 "Confidence-Driven Multi-Scale Model Selection for Cost-Efficient Inference": small-to-large on MMLU, 20-40% compute reduction. Not strong-first, not multilingual, no decomposition stated.
- 2402.15991 C3: calibrated cascade on three cross-lingual benchmarks; lightest model first. No decomposition stated.
Implication: all three escalate from small to large. Our anchor-first direction (strong model first, small members consulted when it is uncertain) and the available-vs-suppressed decomposition were not stated in these abstracts. Absence in an abstract is weak evidence: full-text reading is still required before any "first" claim, and "strong anchor first" may be covered elsewhere (e.g. verification or self-consistency-style methods).

## Full-text check of the three closest cascade papers (2026-12-10)
Method and limit: a subagent read arXiv HTML versions (PDFs came back as binary). Each page was truncated at about 40k characters and the rest was a model-extracted summary, so "not found" is weaker than a full read of the paper. Treat as a screening pass; read the PDFs myself before any "first" claim.
| Question | 2407.02348 Agreement-Based Cascading | 2602.22090 Confidence-Driven Multi-Scale | 2402.15991 C3 |
|---|---|---|---|
| Strong-model-first order or order ablation | not found (starts from cheap models; ablates length/ensemble size) | not found (starts with smallest; ablates P(IK) only) | not found (smallest to largest) |
| Data | vision + SST-2, Twitter Fin., SWAG, GSM8K, CoQA etc.; no languages | MMLU, GPQA, PopQA; no language breakdown | XNLI (15 langs), PAWS-X, QAM, translated GSM8K/TabMWP; per-language tables |
| Available-vs-outvoted or fixed-vs-broken accounting | not found | not found (one 14/21 routing audit only) | not found (accuracy and ECE only) |
| Random-gating baseline at equal rate | not found | not found | not found |
| Headline vs best single model | claims to surpass it (cost: $0.79 vs $2.49/hr on CIFAR-10) | MMLU Llama: 70B 83.57 vs 8B->70B 83.22 at 36% less compute; GPT-4o 86.43 -> 86.85 | PAWS-X Llama-2 70B 70.34 vs C3 67.02 at ~2x; GSM8K 34.13 vs 20.06: C3 does not match the large model |
Implications for our paper: (1) none of the three tests an anchor-first cascade, the recovery/destruction accounting, a random-gating control, or the available-vs-suppressed split, which are still unclaimed by these papers; (2) C3 is the closest multilingual cascade and loses to the large model at matched settings, whereas ours gains over the anchor, but its setting (encoder/small-to-large, tasks differ) is not comparable, so do not claim superiority over it; (3) the 2602.22090 MMLU result (a small-first cascade matching the big model with less compute) is a competing way to save cost, and a small-first cascade should be added as a baseline in our cost-matched comparison if it can be run locally (Qwen2.5-3B -> Llama-8B is feasible).

## Full-PDF read of the three closest cascade papers (2026-12-11; supersedes the truncated-HTML screening above)
Downloaded `arxiv.org/pdf/{2407.02348, 2602.22090, 2402.15991}` (3.2 MB total, local copy in `papers/novelty_pdfs/`, untracked), converted with pdftotext (15,296 / 6,832 / 8,018 words, whole papers), and searched the full text.
- All three order models **ascending** by size (2602.22090: "sorted in ascending order"; 2402.15991: PLMs "arranged in ascending order"; 2407.02348 starts from inexpensive models). Searches for reverse/descending/strong-first order: 0 hits in all three.
- Terms `outvot`, `suppress`, `minority`, `present but`, `oracle`: 0 hits in all three. No availability-vs-suppression decomposition, no recovery/destruction accounting, no oracle-gate analysis.
- "random" appears only as randomness of sampling or dataset selection (2407.02348, 2402.15991), not as a random-gating baseline.
Conclusion: the anchor-first order, the random-gating and oracle-gate controls, and the suppression/unavailability accounting are not present in these three papers (reading is by keyword search of the whole text, then my reading of the hits; not a close line-by-line read). Still not a systematic review: other papers (e.g. verification, self-consistency, mixture-of-agents, router work) may cover strong-first designs, so "first" claims remain unsupported; the paper makes none.

## ARBITER full-text comparison (2026-12-16; supersedes "abstract only" above)

arXiv:2605.26172 v1 (25 May 2026), Cai, Kulik, Choudhury. Read: HTML v1 main text and appendices A-D (by a fetch agent); later appendices only as summaries; PDF not read.

| | ARBITER | KPES |
|---|---|---|
| Unit | samples from one frozen model (K=24) | different models |
| "Right answer present, majority wrong" | defined (Oracle@k, wrong-majority indicator) | suppression |
| No member right / pool vs selection | not analysed in the parts read | pool absence, selection omission |
| Method | re-arbitration with framed and guided re-solves; optional hidden-state residual | accounting; competence-aware aggregation |
| Scope | 3 models separately; GSM8K, MMLU-HS-Math, MATH-500 | HELM MMLU, LRB, CulturalBench, BLEnD |
| Result | +0.23 to +1.77 points mean gain per model over consensus | see paper |

Consequences: do not claim that a correct answer being outvoted is new, or that verifier-style override of plurality is open. ARBITER does answer the earlier question in this audit: it overrides plurality using extra same-model evidence. What remains ours is the model-level accounting across heterogeneous pools and its interaction with member selection.

## Status (2026-12-16)
- The paper claims neither the oracle-recoverable-but-outvoted event (ARBITER) nor selection for complementarity as new. What it claims: measuring pool absence, selection omission and suppression together across different models on the same questions, with selection and aggregator effects.
- Full text read: ARBITER (HTML main text and appendices; the PDF was not read). The DFPE comparison was checked against the published version.
- DFPE: reimplemented from its description on the LRB pools (E66, post hoc); its clustering step merged nothing there, so its diversity step is untested. Not reproduced: ARBITER, the Consensus Trap method. Claims about their performance are not made.
