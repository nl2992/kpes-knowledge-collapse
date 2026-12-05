# Responsible NLP checklist draft (for the ARR form; answers from the repo state, 2026-12-04)
- A. Limitations: yes, "Limitations" section. Risks: ethical considerations section covers misuse of retention methods and the limits of the US/UK contrast.
- B. Artifacts used: HELM MMLU predictions, LLMRouterBench outputs, CulturalBench, BLEnD, open model checkpoints (Qwen2.5, Qwen3, Phi-4-mini, SmolLM3). Licences: to be confirmed per artifact before submission (open item). No new dataset released except cached model outputs and scripts.
- C. Computational experiments: models and parameters listed; local GPU inference on one 8 GB GPU for BLEnD E12/E14 (38,400 passes for E14); everything else CPU on cached outputs; hyperparameters fixed and frozen in the protocol files; seeds reported; summary statistics with template or question bootstrap intervals; software versions to be pinned in the README (open item: transformers 4.57.1, torch 2.6.0+cu124).
- D. Human annotators: none.
- E. AI assistants: used for code and drafting under the authors' direction (disclose per ARR policy).
Open items: licence audit of artifacts; pin software versions in README.
