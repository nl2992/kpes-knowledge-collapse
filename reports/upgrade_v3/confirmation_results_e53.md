# E53 second-anchor confirmation (2026-12-11); protocol confirmation_protocol_e53.md (frozen before scoring; Amendment 1 cost accounting only); analysis run once (e53_analysis.json)

Anchor 2 = Qwen2.5-7B-Instruct (4-bit); members unchanged. T_anchor 6.0, tau 0.5278 frozen from dev. Scoring clean (finite, 0 token-check mismatches). Items: E48's 10,624 (395 clusters) and E49's 4,920 (615 clusters); both were already consumed for the Llama claim (disclosed in the protocol).

| | E48 items | E49 items |
|---|---|---|
| anchor alone | 51.64 | 60.89 |
| full 4-model pool | 51.33 | 60.06 |
| 3-small prob. average | 47.23 | 55.61 |
| random cascade | 51.68 | 60.37 |
| **cascade** (query rate; params/item) | **52.13** (53.4%; 12.8B) | **61.65** (41.7%; 11.7B) |

| Contrast (pp, 95% cluster CI) | E48 items | E49 items |
|---|---|---|
| **P: cascade - anchor** | **+0.49 [-0.39, +1.33] -> not met** | +0.75 [-0.39, +1.89] -> inconclusive by rule (directionally consistent in the script's label) |
| cascade - random cascade | +0.45 [-0.11, +1.03] | +1.28 [+0.41, +2.17] |
| cascade - full pool | +0.80 [+0.43, +1.21] | +1.59 [+0.85, +2.38] |
| cascade - 3-small prob. average | +4.89 [+3.91, +6.02] | +6.04 [+4.61, +7.46] |

## Reading
- **P1 failed as predicted on the dev data and the protocol:** the +1.0 pp rule is not met on E48 items (+0.49, interval includes 0). The Llama-anchor gain did **not** transfer to a stronger anchor. Reason visible in the data: Qwen2.5-7B alone (51.64 / 60.89) is already at or above the full four-model pool (51.33 / 60.06), so the small members add little and sometimes hurt; the earlier gain over Llama came from Llama being weaker than the pool.
- The cascade is still better than the full pool here (+0.80 and +1.59), which shows gating helps when the pool is worse than the anchor, and better than the 3-small average by ~5-6 pp (the anchor does the work).
- Consequence for claims: the supported statement is "adding small members helped a weaker anchor (Llama-8B) on two sets, and did not help a stronger anchor (Qwen2.5-7B)". The anchor cascade is not a general method; it is a cost-saving ensemble whose benefit depends on anchor strength relative to the members. The paper's section and claims registry are updated accordingly.
- Caveats: one extra anchor, same-family member (Qwen2.5-3B), items reused (not fresh), cost units are parameters touched only.
