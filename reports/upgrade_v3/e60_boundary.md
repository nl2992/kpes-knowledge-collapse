# E60 — anchor boundary table (descriptive; 0 forward passes)

ARIS item 4. Script `experiments/e60_boundary.py`, output `experiments/e60_boundary.json`. Uses only cached E48/E49 logits and each anchor's frozen config (no refit). Labelled association, not a test: three anchors, two item sets each, and the E48/E49 item sets are reused across anchors. Mistral is excluded (dropped on dev, never scored on E48/E49). Timing was not measured; compute is the parameter proxy used in the paper.

| anchor | set | query % | anchor | full pool | cascade | cascade-anchor (pp) | anchor-pool (pp) | rescued | destroyed |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3.1-8B | E48 | 54.3 | 48.4 | 49.7 | 49.8 | +1.39 | -1.31 | 8.38 | 6.98 |
| Llama-3.1-8B | E49 | 42.9 | 54.8 | 57.1 | 56.7 | +1.95 | -2.26 | 7.38 | 5.43 |
| Qwen2.5-7B | E48 | 53.4 | 51.6 | 51.3 | 52.1 | +0.49 | +0.31 | 6.81 | 6.32 |
| Qwen2.5-7B | E49 | 41.7 | 60.9 | 60.1 | 61.6 | +0.75 | +0.83 | 5.81 | 5.06 |
| Gemma-2-9B | E48 | 52.3 | 56.7 | 55.6 | 56.9 | +0.11 | +1.15 | 5.40 | 5.29 |
| Gemma-2-9B | E49 | 38.2 | 63.5 | 62.0 | 63.2 | -0.26 | +1.52 | 4.07 | 4.33 |

Rescued = anchor wrong and cascade right; destroyed = the reverse (percent of all items). The six cascade-minus-anchor values match the earlier E48/E49/E53/E57 analyses (consistency check; Qwen2.5-7B on E49 +0.75 was not reported separately before).

**Reading (association only).** Across the six cells the cascade gain falls as the anchor's lead over the full pool grows: positive and largest when the anchor is below the pool (Llama: -1.31 and -2.26 pp, gains +1.39 and +1.95), small when the anchor is roughly level with it (Qwen), and zero or negative when it is clearly above (Gemma). Rescued minus destroyed shrinks in the same order. This fits the explanation given in the paper (the cascade can only add what the pool knows that the anchor does not) but six cells from three anchors cannot establish it, and the ordering is not exact (Qwen E48 gains more than Gemma E48 despite a smaller lead gap). Whenever the anchor is queried-on, anchor accuracy is low (33-41%), so the cascade acts on the items where the anchor is least reliable in every cell; the difference is whether the pool is better there.
