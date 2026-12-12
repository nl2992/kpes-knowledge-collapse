# E58 — reliability diagnosis on a different benchmark (MMLU-Redux), frozen before scoring

Date frozen: 2026-12-12. Origin: ARIS review (Codex gpt-6.1-sol, medium), `docs/reviews/aris_next_runs_2026-12-12.md`, item 1. **Deviation from the ARIS suggestion (disclosed):** it proposed MMLU-Pro; MMLU-Pro has up to 10 options, which is incompatible with the four-position rotation design, so MMLU-Redux (4 options, already on disk) is used. MMLU-Redux was touched earlier only by the exploratory script `e01b_followup.py`; no E55-style analysis was run on it.

**Question.** Does the E14/E55 finding (a reliable singleton member is usually outvoted by a plurality of the other two) hold on knowledge questions outside BLEnD?

**Items.** MMLU-Redux items with `error_type == "ok"` and 4 options (5,330 items, 57 subjects). 1,400 drawn uniformly at random (seed 20261212, sorted-qid permutation), `experiments/mmlu/e58_sample.csv`; sha256 of qids `a8ac3962...badf7`. Cluster unit for bootstrap = subject (57 clusters; the pre-set analogue of the E55 template cluster, more conservative than item clusters).

**Members (frozen, as E55).** Qwen2.5-3B-Instruct, Qwen3-1.7B, SmolLM3-3B; natural scoring (prefix "Answer:", tokens " A".." D", contextual token check asserted), same calibration-rank tie-break as E55 (`e12_blend_analysis_test_primary.json` acc ranks). No fitting on these items.

**Design (identical to E55).** Stage 1: every item at f=0, r=0..3 (16,800 passes). Screen: exactly one member 4/4 correct and the other two ≤2/4. Stage 2: remaining 8 presentations (f=1,2 x r=0..3) for screen-passing items, 24 passes each; if more than the budget allows, random subset (seed 20261212). Hard cap **20,000 passes**.

**Singleton definition (as E55).** Exactly one member correct in ≥10/12 presentations, the other two ≤4/12. Items not passing the stage-1 screen are not scored on stage 2 and cannot be singletons (disclosed limitation, as in E55).

**Primary endpoint and rule.** Q_rel = share of the 12 presentations on which the plurality of the three members is wrong, averaged over singletons, Poisson subject-cluster bootstrap (2,000 draws, seed 20261206, 97.5% interval). **Replicated iff ≥20 singletons and Q_rel lower bound > .50**; ≥20 singletons with point > .50 but lower ≤ .50 = directionally consistent, not replicated; <20 singletons = no verdict. Verdict reported whatever it is; no re-run.

**Secondary (descriptive, stage 1 only, all 1,400 items, f=0).** Accuracy of each member, plurality, best single; fraction of plurality errors with no correct member (unavailable) vs at least one correct member (suppressed), subject-cluster CI. Not a success criterion.

**Not claimed.** Not an independent test of templates (different benchmark and item-writing process, same three models and presentation design). Three small models only; 3B-class models are weak on MMLU, so unavailability may dominate; that outcome is reported as is.
