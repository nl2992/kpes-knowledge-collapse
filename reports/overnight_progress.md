# Overnight progress log (append-only)
## Checklist
- [x] WP0 freeze, input audit (experiments/overnight_inputs.json)
- [ ] E20 cached-output search (HELM MMLU, LRB corrected)
- [x] R1 family-balanced, R3 stacker, R4 gate implemented + tested (src/kpes/retention.py, tests/test_retention.py; code-only features). R2 calibrated-probability aggregation needs logits: BLEnD/INCLUDE only, to do in E23/E24
- [ ] R3 stacker, R4 gate
- [x] E23 scoring done (25,405 passes, 0/20,324 token mismatches per model); reanalysis k=3 done (experiments/e23_reanalysis_blend_k3.json); k=5 and report still to do
- [ ] E24 INCLUDE audit, throughput benchmark, dev scoring, frozen test scoring
- [ ] E25 matched cost / holdouts / self-ensemble
- [ ] E26 stats + figures
- [ ] claims_audit, Codex method review, manuscript update, final verdict
## Log
- 2026-12-08 tick0: branch + protocol created.
- 2026-12-08 tick1: WP0 done; input hashes for processed benches written. Next: E20 design (dev/test split of cached pools).
- 2026-12-08 tick2: R1, R3, R4 implemented and unit-tested (3 tests pass). Cached HELM/LRB benches carry answer codes only (no probabilities), so R2 applies only to BLEnD/INCLUDE logits. Next: E20 runner on LRB flagship/HELM with calibration/dev split.
- 2026-12-08 tick3: E20 runner experiments/e20_retention_dev.py written; smoke on CulturalBench (2 seeds) works (r3/r4 ~ stacked/competence there; family_balanced hurts when it up-weights weak models). Launched LRB flagship 5-seed run (nohup, CPU, log e20_lrb.log). Next: read result, run helm_mmlu and culturalbench full.
- 2026-12-08 tick4: E20 LRB flagship (5 seeds, dev split) done: no method beats best single by more than +0.5 pp (pairwise@k5 group_competence +0.49 pp); r3/r4 add nothing over group_competence; r4==r3 (gate fires like argmax). Frontier pool leaves little room with code-only features. Launched HELM MMLU 3-seed run (nohup). Next: read HELM, then E23 BLEnD corrected scoring plan (GPU).
- 2026-12-08 tick5: E20 HELM MMLU (3 seeds) done: correction: only pairwise@k5 r3/r4 equal stacked; topk@k5 r4_gate acc .8886 (+1.47 pp vs best single, +0.16 pp over group_competence, worst5 .695 vs .679), a dev-set number only. GPU was free; froze reports/e23_protocol.md and launched E23 corrected BLEnD scoring (5,081 items x 5 models, 25,405 passes, nohup, log e23.log; e14_score.py got E14_P0_ONLY switch). Next: monitor E23 by outputs only; meanwhile INCLUDE schema/licence audit (CPU).
- 2026-12-08 tick6: fixed E23 crash (prompt_samples key with P0-only), relaunched E23. INCLUDE-2.0 not on Hub; original INCLUDE (CohereLabs/include-base-44, Apache-2.0) downloaded, 1,600-item sample (8 languages, dev/test by (language, subject) cluster) frozen in reports/e24_protocol.md. No models scored on it yet. Next: E23 progress; throughput benchmark; then scoring INCLUDE dev with the five models after E23 (GPU serial).
- 2026-12-08 tick7: wrote experiments/e24_score.py (INCLUDE scorer, cap 8,000, token check asserted). Not run (GPU busy with E23). Dev split to be scored after E23.
- 2026-12-08 tick8: E23 scoring finished; INCLUDE dev scored (5 models). e23_reanalysis.py (BLEnD cal->test, corrected logits, retrospective): top-k plurality +2.33 pp over best single (SmolLM3), r3p_specialist +2.91 pp [+1.56,+4.21], r4p_gate same, r2_prob_average +2.85, group_competence +1.55; r3p vs group_competence +1.36 pp. Greedy and top-k pick the same k=3 ensemble. Pairwise ensemble: r3p +0.98 [+0.08,+1.89]. These are retrospective (test split was inspected); the held-out decision is INCLUDE test. Next: freeze KPES-R config (r3p/r4p, k, selector) on BLEnD cal + INCLUDE dev only, Codex review, then score INCLUDE test.
- 2026-12-08 tick9: KPES-R config frozen on INCLUDE dev (cluster-CV; experiments/e24_frozen_config.json, addendum in reports/e24_protocol.md): topk k=3, primary r3p_specialist, strongest baseline plurality; dev CV best single .443, plurality/r3p .473, r4p .480. Codex review of the freeze launched (review-stage/E24_FREEZE_REVIEW.md, running). Test not scored. Next: read review, fix defects, then score INCLUDE test (GPU) and analyse.
- 2026-12-08 tick10: Codex freeze review still running (no output yet); wrote experiments/e24_analysis.py (frozen contrasts incl. suppression reduction and lower-quartile). Not run (needs test logits). Next: when review lands fix defects, then score INCLUDE test and run e24_analysis.py.
