# E58 results — reliability diagnosis on MMLU-Redux (protocol: e58_protocol.md, frozen and committed before scoring)

Run once on 2026-12-12; ARIS-guided (docs/reviews/aris_next_runs_2026-12-12.md). 1,400 random "ok" MMLU-Redux items (57 subjects), three frozen members, natural scoring, 0 token mismatches (5,600 stage-1 presentations per model). 123 items passed the stage-1 screen; all were scored in stage 2. Total 19,752 passes (cap 20,000).

**Verdict (pre-set rule): replicated.** 48 reliable singletons from 32 subjects (>=20). Q_rel = .651 [.576, .725] (97.5%, Poisson subject-cluster bootstrap); lower bound above .50. Decomposition: unavailable .042 [.026, .059], suppressed .609 [.535, .683]. By rotation: .563, .694, .701, .646 (rotation 0 interval [.440, .705] spans .50; not part of the rule).

**Secondary, descriptive (stage 1, f=0, all 1,400 items).** Member accuracy .654 (Qwen2.5-3B), .569 (Qwen3-1.7B), .611 (SmolLM3-3B); plurality .649, best single .654 (plurality does not beat the best member). Share of plurality errors with no correct member (unavailable) .512 [.473, .547], suppressed .488 [.453, .527]. So on this benchmark about half of all plurality errors are unavailability; the suppression-dominant result applies to the reliable-singleton subset, not to the whole pool.

**Caveats.** Different benchmark and item writers, but the same three models and presentation design. Singletons are found only among screen-passing items (as E55). The 3B-class members are weak on MMLU, and subject clusters are few (57, 32 with singletons). Not a test of other model families or larger models. The BLEnD point estimates (.605, .690) and this (.651) are not compared as effect sizes.

**Addendum 2026-12-15.** The estimate above selects singletons and measures plurality error on the same presentations. The held-out re-analysis (`e62_heldout_reliability.md`) does not establish a majority plurality failure; read this result with that one.
