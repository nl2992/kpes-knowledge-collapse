# Open-items loop (started 2026-12-08)
Rules: local GPU only, no paid APIs, no tuning on held-out test, Codex 6.1 medium only for helper work (no retry loops), commit and push after each item, paper body must still end on page 8.

## Checklist (one item per tick; tick when done, log result below)
- [x] 1. Licences: Phi-4-mini, Qwen2.5-1.5B, Qwen3-1.7B (HF cards via fetch), HELM/LLMRouterBench upstream terms; update reports/responsible_nlp_checklist.md
- [ ] 2. Family-holdout analysis on cached logits (BLEnD e23 + INCLUDE): leave one model family out of the pool, rerun frozen KPES-R vs plurality; CPU only
- [ ] 3. Baselines DFPE/LENS/CAAF-style (simple reimplementations from their papers, cached logits, CPU) against frozen plurality/R3p on INCLUDE test and BLEnD
- [ ] 4. E16 v2 runner (pilot e16_pilot.py) and sandboxed code check: scope, then run only if under a hard cap
- [ ] 5. Claims audit and paper appendix update for anything new; rebuild (body ends page 8), tests, commit, push, stop loop

## Log
- 2026-12-08 tick1: item 1 done. Phi-4-mini MIT, Qwen2.5-1.5B and Qwen3-1.7B Apache-2.0, HELM code Apache-2.0 (all fetched). HELM/LLMRouterBench prediction-data licences remain unstated upstream; checklist says not to redistribute raw outputs.
