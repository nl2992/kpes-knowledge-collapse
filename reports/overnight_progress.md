# Overnight progress log (append-only)
## Checklist
- [x] WP0 freeze, input audit (experiments/overnight_inputs.json)
- [ ] E20 cached-output search (HELM MMLU, LRB corrected)
- [x] R1 family-balanced, R3 stacker, R4 gate implemented + tested (src/kpes/retention.py, tests/test_retention.py; code-only features). R2 calibrated-probability aggregation needs logits: BLEnD/INCLUDE only, to do in E23/E24
- [ ] R3 stacker, R4 gate
- [ ] E23 BLEnD corrected full scoring (25,405 passes) + reanalysis
- [ ] E24 INCLUDE audit, throughput benchmark, dev scoring, frozen test scoring
- [ ] E25 matched cost / holdouts / self-ensemble
- [ ] E26 stats + figures
- [ ] claims_audit, Codex method review, manuscript update, final verdict
## Log
- 2026-12-08 tick0: branch + protocol created.
- 2026-12-08 tick1: WP0 done; input hashes for processed benches written. Next: E20 design (dev/test split of cached pools).
- 2026-12-08 tick2: R1, R3, R4 implemented and unit-tested (3 tests pass). Cached HELM/LRB benches carry answer codes only (no probabilities), so R2 applies only to BLEnD/INCLUDE logits. Next: E20 runner on LRB flagship/HELM with calibration/dev split.
- 2026-12-08 tick3: E20 runner experiments/e20_retention_dev.py written; smoke on CulturalBench (2 seeds) works (r3/r4 ~ stacked/competence there; family_balanced hurts when it up-weights weak models). Launched LRB flagship 5-seed run (nohup, CPU, log e20_lrb.log). Next: read result, run helm_mmlu and culturalbench full.
