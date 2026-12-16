# E61 results - option-position audit, extension on 400 new items (protocol: e61_protocol.md)

Protocol, scorer and analysis script committed before scoring (8a8b2e2). Analysis run once on 2026-12-16 (`experiments/e61_analysis.py`, output `experiments/e61_analysis.json`). 400 E48 items disjoint from E59 (ids `experiments/e61_items.txt`, sha256 of the id list 424f7b63...), 41 languages, 170 clusters, 36,800 new passes, 0 contextual token mismatches.

**Primary (pre-set rule): robustness NOT claimed.** Four-model calibrated log-prob sum, suppressed share of pool errors: identity order .549 (93 unavailable, 113 suppressed), mean over 24 orderings .538 (range .488 to .583). D = -1.1 pp, 95% cluster-bootstrap interval [-6.4, +4.5]. The interval is not within (-5, +5): "sensitive or imprecise".

**Secondary (descriptive).** Plurality of the three small members: identity .445 (117 / 94), ordering mean .422 (range .359 to .491), D = -2.4 pp [-7.8, +3.0].

**Position effects.** Accuracy range across orderings: Qwen2.5-3B .423-.495, Phi-4-mini .345-.435, SmolLM3 .355-.413, Llama-8B .420-.483. Phi-4-mini picks displayed B 45.9% of the time (D 11.4). Permutation-averaged members beat identity-order members for all four (.498 vs .478, .455 vs .403, .425 vs .400, .475 vs .438).

**Relation to E59.** E59 stands unchanged (D = +3.3 [-5.0, +11.2], 200 items). The two point estimates have opposite signs and neither interval lies within +/-5 pp. No pooled estimate is computed, as the protocol requires.

**Run record (deviations from a single uninterrupted pass).** Four launches: the first (2026-12-13) died with a CUDA out-of-memory error after checkpointing 6,800 of SmolLM3's 9,200 passes; the second (2026-12-13) stopped at 8,994; the third (2026-12-14) completed SmolLM3 and Phi-4-mini and part of Qwen; the fourth (2026-12-16) completed Qwen and Llama. Each resumed from the checkpoint with the frozen scorer unchanged. Resuming changes batch composition, and bfloat16 padding can move logits slightly.

**File notes.** The id-list hash 424f7b63... is over the newline-joined ids, is logged in `e61_score*.log` and was identical in all four launches; the file on disk has CRLF line endings, so `sha256sum` gives a different value (457839b5...). The frozen analysis script writes "see e59_score.log" into `items_sha256_note`; that is a copy slip for the E61 logs.
