# E55 reliability replication: results (analysis run once, 2026-12-11; protocol `e55_reliability_protocol.md`, frozen before scoring)

Scored: 1,296 new BLEnD test items (196 templates), three frozen top-k members, natural scoring, 0 token-check mismatches. Stage 1 screen passed 114 items (budget allowed 185, so no truncation). Total 18,288 forward passes, under the 20,000 cap. Outputs: `experiments/e55_analysis.json`, `experiments/e55_analysis.py`.

## Verdict under the pre-set rule: **replicated**
Gate met (49 reliable singletons from 36 templates, at least 20). Q_rel (plurality wrong, mean over singletons) = **.690, 97.5% template-cluster CI [.617, .762]**; lower bound above .50.

| Sample | reliable singletons | templates | Q_rel [97.5% CI] | reliable member wrong | unavailable | suppressed |
|---|---|---|---|---|---|---|
| E55 (new items) | 49 | 36 | .690 [.617, .762] | .063 | .041 | .650 |
| E14-S, all 640 items (same rule) | 34 | 25 | .605 [.489, .727] | .061 | .056 | .549 |
| E14-S, screen-passing items only | 29 | 21 | .603 [.486, .740] | .049 | .043 | .560 |
| Pooled E14-S screen + E55 (descriptive) | 78 | 49 | .658 [.589, .726] | .058 | .042 | .616 |

By rotation (E55, 95%-style bootstrap quantiles at the 97.5% endpoints): .694, .694, .721, .653, all with lower bounds above .50.

## Reading
- Most of the wrong plurality is suppression (correct member outvoted, about .65), not unavailability (about .04) and not the reliable member being wrong (about .06). This matches E14/E14-S.
- The screen does not manufacture the effect: restricted to screen-passing items, E14-S gives .603, essentially the unscreened .605. The screen can only drop singletons (it kept 29 of 34 on E14-S).
- E55's point estimate (.690) is higher than E14-S (.605). I do not interpret that as a stronger effect: the two intervals overlap, singleton counts are 49 and 34, and singleton sets are chosen by the same stability rule, which favours items with clear structure. The pooled .658 is descriptive only.
- E14-S's H1 lower bound (.489) was fragile; E55 clears .50 on new items, so the fragility call in the paper can now be stated as "not supported under natural scoring in E14-S, replicated on new items in E55".

## Limits
New items but not new templates: the E55 items span 196 of the 198 test templates, and E14 used 190 of them, so the samples are not independent and clusters are shared. Only the three top-k members and BLEnD MCQ with small local models; selection of the ensemble used older calibration; BLEnD contamination unknown; the singleton definition (10/4 of 12) and the screen are design choices fixed beforehand. No generation, API or download was used.

**Addendum 2026-12-15.** The estimate above selects singletons and measures plurality error on the same presentations. The held-out re-analysis (`e62_heldout_reliability.md`) does not establish a majority plurality failure; read this result with that one.
