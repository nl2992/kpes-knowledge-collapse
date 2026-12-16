# E62: held-out re-analysis of the reliable-singleton results (post hoc, 2026-12-15)

**Why.** E14, E55 and E58 choose "reliable singleton" items using all 12 presentations and measure plurality error on the same 12. The choice conditions on the outcome. An external review raised this for E55/E58; E14 H1 has the same design and is included here.

**Status.** Post hoc, run after the original estimates (and the reviewer's held-out point estimates) were known. Cached logits, 0 model passes. Code `experiments/e62_heldout_reliability.py`, output `experiments/e62_heldout_reliability.json`. Bootstrap as in E55/E58 (same seed, 2,000 draws, 97.5%).

**Design.**
- E55, E58: pick the member from the four stage-1 presentations (the frozen screen: one member 4/4, the other two at most 2/4); measure on the eight stage-2 presentations. One direction only, because stage-2 presentations exist only for screen-passing items. The held-out presentations also use different prompt wordings.
- E14, E14-S: all items have all 12 presentations. Pick on one wording's four rotations, measure on the other eight, rotate over the three wordings and pool.
- The population is screen-passing items, not the 10-of-12 singletons of the original analyses.

| sample | selected | plurality wrong | picked member right | unavailable | suppressed |
|---|---|---|---|---|---|
| BLEnD (E55 sample) | 114 items, 73 templates | 0.555 [0.482, 0.626] | 0.837 [0.789, 0.885] | 0.098 [0.060, 0.138] | 0.457 [0.401, 0.510] |
| MMLU-Redux (E58 sample) | 123 items, 48 subjects | 0.484 [0.434, 0.538] | 0.879 [0.848, 0.907] | 0.080 [0.057, 0.106] | 0.403 [0.359, 0.454] |
| BLEnD E14-S (natural scoring), cross-fit | 67/69/66 items per fold | 0.453 [0.380, 0.522] | 0.899 [0.862, 0.928] | 0.064 [0.042, 0.090] | 0.389 [0.321, 0.455] |
| BLEnD E14 (frozen scoring, D1), cross-fit | 50/58/62 items per fold | 0.438 [0.377, 0.499] | 0.876 [0.840, 0.906] | 0.076 [0.053, 0.102] | 0.361 [0.305, 0.418] |

E55/E58 other two members' mean held-out accuracy: 0.271 and 0.296.

**Verdict under the original rule (lower bound above .50).** E55: directionally consistent, not replicated. E58: not replicated. E14 and E14-S: no lower bound above .50 either, and both point estimates are below .50.

**What survives.** The picked member stays far more accurate than the other two on other presentations, and most of the plurality's errors on these items are suppression. A majority plurality failure is not established in any of the four.

**Limits.** Presentations of one item are not independent observations of knowledge; "held-out" means other presentations of the same item, not other items. Same three small members throughout.
