# E57 results (Gemma-2-9B anchor; analysis run once 2026-12-11; protocol `confirmation_protocol_e57.md`, committed before scoring)

| | n | anchor | full pool | cascade | cascade - anchor [95% CI] | query rate |
|---|---|---|---|---|---|---|
| P1 E48 items | 10,624 | 56.74 | 55.59 | 56.85 | **+0.11 [-0.46, +0.70]** (rule NOT MET) | 52.3% |
| P2 E49 items | 4,920 | 63.48 | 61.95 | 63.21 | -0.26 [-1.32, +0.81] (inconclusive or negative) | 38.2% |

Secondaries (descriptive, no multiplicity claim): cascade minus random cascade +0.69 [+0.18, +1.21] on E48 and +0.57 [-0.24, +1.36] on E49; cascade minus full pool +1.26 [+0.95, +1.63] and +1.26 [+0.67, +1.87]; cascade minus 3-small probability average +9.62 and +7.60.

## Reading
- As disclosed from dev data, the cascade does not beat this anchor: the anchor is above the full pool on both sets, so consulting the members cannot add on average. Transfer to a stronger anchor failed for the second time (after Qwen2.5-7B).
- Gating information is not nothing here: the cascade is ahead of random querying at the same rate on E48 (+0.69, interval above zero, uncorrected), yet that only recovers part of the loss from averaging in weaker members; it does not turn into a gain over the anchor.
- The cascade does beat the full pool (+1.26) because it avoids the weaker members' votes on confident items: that is a statement about the pool, not a method win over the anchor.
- Mistral-7B was dropped on dev (below every member), so the claim "different family" rests on Gemma only. Items are the ones already used for the Llama-anchor claim.
