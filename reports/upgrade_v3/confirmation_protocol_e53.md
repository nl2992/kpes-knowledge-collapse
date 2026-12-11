# E53 second-anchor confirmation (FROZEN 2026-12-11, committed before any E48/E49 item is scored by this anchor)

Question: does the anchor-first cascade generalise to a different strong anchor? Anchor 2: Qwen2.5-7B-Instruct (unsloth bnb-4bit, rev bdd40416...). Members unchanged (Qwen2.5-3B, Phi-4-mini, SmolLM3-3B; their cached E48/E49 scores are reused). Frozen config `experiments/e53_frozen_config.json` from DEV only (8,900 items; scores sha256 ebb8f938...): anchor temperature 6.0 (NLL grid), member temperatures unchanged, tau = 0.5278 (dev median of the anchor's calibrated max-prob), same rule as E48.

## Dev evidence disclosed before scoring (so the expectation is on record)
Dev accuracy: anchor 52.76%, full 4-model pool 52.64% (below the anchor), frozen cascade 53.18% in-sample (+0.42 pp over the anchor; in-sample, so likely optimistic). With the E48 power (MDE ~1.1 pp), I **expect P1 to fail** on E48. The run is done to learn whether the E48/E49 result depends on the weaker Llama anchor, not because success is expected.

## Data and status of the items
E48's 10,624 items and E49's 4,920 items were already consumed for the Llama-anchor claim. This is a different claim (second anchor), frozen before this anchor ever scored them, but the item sets are not fresh; any positive result is therefore reported with that caveat.

## Hypotheses (all pre-set)
- **P1 (E48 items):** micro accuracy of cascade minus anchor alone; 95% paired cluster-bootstrap CI (clusters language|subject, 2,000 draws, seed 5). Success iff lower bound > 0 and point >= +1.0 pp (same rule as E48). Otherwise "not met", reported as such.
- **P2 (E49 items):** same contrast, descriptive (underpowered by design), label rule as E49 (success / directionally consistent / inconclusive).
- Secondaries (descriptive, 95% CI, no multiplicity claim): cascade minus random cascade (seed 47, realised rate), minus full pool, minus 3-small probability average; query rate and parameters touched (anchor 7.6B nominal; use 7.0 for cost units as in the dev config note: members 9.8B, full pool 16.8B).
- Not claimed regardless of outcome: anything about other anchors, verification, cost-matched stronger single model.

## Failure handling
Non-finite logits abort. A failed P1 is reported as failed and not rerun. If both P1 and P2 fail, the paper's statement becomes "the anchor-cascade gain was shown for one anchor (Llama-3.1-8B) and did not transfer to Qwen2.5-7B, whose own accuracy already matches the full pool".

## Amendment 1 (2026-12-11, cost accounting only; written before any E53 confirmation score exists, scoring in progress for e48 items only 6,800 of 10,624 with no outcome inspected)
The protocol text above says to "use 7.0" for the anchor's parameters; that was a slip. Qwen2.5-7B has about 7.6B parameters, so the cost units are: anchor 7.6B, members 9.8B total, full pool 17.4B. `experiments/e53_analysis.py` uses 7.6. No hypothesis, threshold or success rule changes.
