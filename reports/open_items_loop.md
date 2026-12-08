# Open-items loop (started 2026-12-08)
Rules: local GPU only, no paid APIs, no tuning on held-out test, Codex 6.1 medium only for helper work (no retry loops), commit and push after each item, paper body must still end on page 8.

## Checklist (one item per tick; tick when done, log result below)
- [x] 1. Licences: Phi-4-mini, Qwen2.5-1.5B, Qwen3-1.7B (HF cards via fetch), HELM/LLMRouterBench upstream terms; update reports/responsible_nlp_checklist.md
- [x] 2. Family-holdout analysis on cached logits (BLEnD e23 + INCLUDE): leave one model family out of the pool, rerun frozen KPES-R vs plurality; CPU only
- [ ] 3. Baselines DFPE/LENS/CAAF-style (simple reimplementations from their papers, cached logits, CPU) against frozen plurality/R3p on INCLUDE test and BLEnD
- [ ] 4. E16 v2 runner (pilot e16_pilot.py) and sandboxed code check: scope, then run only if under a hard cap
- [ ] 5. Claims audit and paper appendix update for anything new; rebuild (body ends page 8), tests, commit, push, stop loop

## Log
- 2026-12-08 tick1: item 1 done. Phi-4-mini MIT, Qwen2.5-1.5B and Qwen3-1.7B Apache-2.0, HELM code Apache-2.0 (all fetched). HELM/LLMRouterBench prediction-data licences remain unstated upstream; checklist says not to redistribute raw outputs.
- 2026-12-08 tick2: item 2 done (experiments/e27_subsets.py, e27_subsets.json). All 10 k=3 subsets of the pool, aggregators fitted on cal/dev, test eval, exploratory (INCLUDE test already scored once; nothing tuned). Holding out a whole family is impossible for Qwen (2 models left). INCLUDE: R3p minus plurality is positive in 8/10 subsets (-2.9 to +3.9 pp) but the 95% CI excludes 0 only for the two most diverse subsets (Qwen2.5-1.5B or 3B + Phi + SmolLM3: +3.9 [1.6,5.9], +3.0 [0.2,4.4]); the frozen subset (Qwen2.5-3B, Qwen3, SmolLM3) is +0.3. Plurality exceeds best-in-subset by at most +3.8 pp. BLEnD: R3p minus plurality is +0.0 to +1.3 pp, CI excludes 0 in 2/10. Reading: gains concentrate where members come from different families; the frozen choice was not that one. Post hoc, not confirmatory, cannot be claimed as a result of KPES-R.
