# Responsible NLP checklist draft (for the ARR form; answers from the repo state, 2026-12-04)
- A. Limitations: yes, "Limitations" section. Risks: ethical considerations section covers misuse of retention methods and the limits of the US/UK contrast.
- B. Artifacts used: HELM MMLU predictions, LLMRouterBench outputs, CulturalBench, BLEnD, open model checkpoints (Qwen2.5, Qwen3, Phi-4-mini, SmolLM3). Licences: to be confirmed per artifact before submission (open item). No new dataset released except cached model outputs and scripts.
- C. Computational experiments: models and parameters listed; local GPU inference on one 8 GB GPU for BLEnD E12/E14 (38,400 passes for E14); everything else CPU on cached outputs; hyperparameters fixed and frozen in the protocol files; seeds reported; summary statistics with template or question bootstrap intervals; software versions to be pinned in the README (open item: transformers 4.57.1, torch 2.6.0+cu124).
- D. Human annotators: two annotators (one an author) labelled 863 distinct BLEnD free-form answers post hoc (Appendix anchorapp); no payment, no personal data. No other annotation.
- E. AI assistants: used for code and drafting under the authors' direction (disclose per ARR policy).

## Artifact licences (2026-12-04; verified = read from a cached card or a fetched page, to confirm = from general knowledge)
| Artifact | Licence | Status |
|---|---|---|
| BLEnD data | CC BY-SA 4.0 | verified (HF card). Released derived files (manifests, cached outputs) must carry CC BY-SA 4.0 |
| CulturalBench | CC BY 4.0 | verified (HF card, paper) |
| LLMRouterBench code | MIT | verified (LICENSE file in repo) |
| SmolLM3-3B | Apache-2.0 | verified (cached card) |
| Qwen2.5-3B-Instruct | Qwen research licence (non-commercial) | verified (HF card, search); we use it for research only and do not redistribute weights |
| Qwen2.5-1.5B-Instruct, Qwen3-1.7B | Apache-2.0 | verified (HF card YAML, 2026-12-08) |
| Phi-4-mini-instruct | MIT | verified (HF card YAML and body, 2026-12-08) |
| HELM code | Apache-2.0 | verified (LICENSE file, 2026-12-08) |
| INCLUDE (base 44) | Apache-2.0 | verified (dataset card in data/raw/include_base_44/README.md) |
| Llama-3.1-8B-Instruct (4-bit repack) | Llama 3.1 Community License | used as anchor, member and judge for research only; weights are not redistributed; licence text not re-fetched this session |
| HELM MMLU predictions, LLMRouterBench model outputs | follow upstream terms | data licence not stated in the code licence; outputs of commercial APIs are subject to provider terms; do not redistribute raw outputs |

Software (pinned in README): Python 3.13.1, numpy 2.4.2, scipy 1.17.1, pandas 3.0.1, torch 2.6.0+cu124, transformers 4.57.1, scikit-learn 1.6.1, matplotlib 3.10.8. Model revisions are recorded in each `presentations.meta.json`.
No rows remain marked 'to confirm' except the Llama licence text noted above.

## Updates 2026-12-20
- LLMRouterBench venue verified: Findings of ACL 2026, ACL Anthology 2026.findings-acl.1881 (web search, 2026-12-20); the bib entry now carries the anthology id. Shazeer 2017 (ICLR) and INCLUDE (ICLR 2025) were checked earlier.
- Compute (actual). Local inference on one RTX 4060 Laptop GPU (8 GB): BLEnD E12 and E14 (38,400 passes for E14), CulturalBench open models, INCLUDE logits for three 3B-class models, the anchor cascade (4-bit Llama-3.1-8B) and the free-form check. The v4 analyses E68 to E83 are CPU only on cached outputs (minutes each, E68 about ten minutes). No API cost was incurred beyond the earlier CulturalBench Codex runs listed in Appendix methods.
- Human annotation: see item D above.
