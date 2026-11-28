# Literature map — Paper 3

PDFs are in `papers/pdf/<key>.pdf` (local only). Every title below was checked against the PDF's first page on 2026-11-28. What each paper *claims* still has to be checked by reading it (the numbers quoted come from the initial research memo).

| key | paper | why it matters | extract when reading |
|---|---|---|---|
| kim2025correlated | Correlated Errors in LLMs (ICML 2025) | foundational: ~60% same wrong answer given both wrong; data in `external/llm_correlated_errors_public` | exact metric definitions, model list, which data is question-level |
| wright2026whose | What and Whose Knowledge? (EMNLP 2026) | competes directly on the theme; 27 models, 155 topics, 12 countries; RAG raises diversity | diversity measure; whether they study selection at all |
| correlation_mirage2026 | The Correlation Mirage (EMNLP 2026) | copula dependence over 4,497 models, so copulas alone are no longer novel | whether they look at tail / joint-failure dependence (must not overlap with E1) |
| complementary_moa2026 | Mixture of Complementary Agents (arXiv 2605.24048) | **closest competitor**, reproduce first | greedy objective, datasets, budget, released code? |
| tekin2026rlfocal | RL-Focal (ICML 2026), "Dynamic Optimizations of LLM Ensembles with Two-Stage RL Agents" | strongest learned baseline (+8.48% vs best single model) | focal diversity definition, code, pool size |
| dfpe2026 | DFPE: Diverse Fingerprint Ensemble (EACL Findings 2026) | practical baseline | fingerprint construction, weighting rule |
| core2026 | CoRE, "Harnessing Consistency for Robust Test-Time LLM Ensemble" (EACL Findings 2026) | aggregation baseline | consistency score; how it handles minority answers |
| diversity_collapse2026 | Diversity Collapse in Multi-Agent LLM Systems (ACL Findings 2026) | aggregation-induced collapse (open-ended tasks) | relation to suppression decomposition |
| ijcai2026survey | Harnessing Multiple LLMs (IJCAI 2026 survey) | taxonomy for related work | benchmark list |
| krause2008robust | Robust Submodular Observation Selection (JMLR 2008) | Saturate = worst-case coverage baseline | the algorithm and its approximation guarantee |
| wang2024moa, wang2023selfconsistency | MoA, self-consistency | standard baselines | — |
| sagawa2020groupdro | Group DRO | KPES-2 ingredient | — |
| hu2024routerbench, chiu2025culturalbench, myung2024blend, singh2024globalmmlu | datasets | data | group labels available |

## Added 2026-11-28 (second batch, titles verified)
| key | why |
|---|---|
| llmrouterbench2026 | dataset paper (arXiv 2601.07206 / ACL Findings 2026); notes that routers miss models when only a few answer correctly, which is our suppression story |
| consensus_trap2026 | correct minorities lose to a corrupted majority (Liu, …, Conitzer); KPES-4 competitor |
| consensus_not_verification2026, agentauditor2026 | voting fails on systematic errors; auditing reasoning recovers minority answers |
| choir2026, memetic_drift2026 | diversity / consensus dynamics in ensembles |
| wilder2018risk | CVaR submodular baseline |
| schneidman2006pairwise | **key methodological precedent**: pairwise max-ent models of neural populations; our E1 is the LLM analogue, so cite it and contrast with it |
| peterson2024knowledgecollapse, bommasani2022monoculture, toups2023ecosystem, kleinberg2021monoculture, wu2024generativemonoculture, padmakumar2024writing, shumailov2024modelcollapse | framing for the theme (monoculture, outcome homogenisation, knowledge / model collapse) |
| jiang2023llmblender, li2024moreagents, chen2024morecalls | ensemble baselines and scaling |

## Still to obtain
- Maehara (2015) risk-averse submodular (Operations Research Letters; no open PDF found)
- *Consensus Drift* (EMNLP 2026): no paper by that name found in search; ask where the memo got it

## Novelty risk checklist (re-check before writing)
- [ ] Does Correlation Mirage or Wright et al. measure joint failure beyond pairwise? If so, E1 becomes a replication.
- [ ] Does Complementary-MoA or RL-Focal use worst-group or uncertainty-adjusted objectives?
- [ ] Search arXiv for "higher-order" + "LLM ensemble" + "joint failure" from 2026 onward.
