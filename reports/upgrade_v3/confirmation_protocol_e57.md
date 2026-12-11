# E57 third-family anchor confirmation (FROZEN 2026-12-11, committed before any E48/E49 item is scored by this anchor)

Question: does the anchor-first cascade transfer to a strong anchor from a different family? Anchor: Gemma-2-9B-it (unsloth bnb-4bit, rev 27b027bc..., about 9.2B parameters). Members unchanged (Qwen2.5-3B, Phi-4-mini, SmolLM3-3B; cached E48/E49 scores reused). Config `experiments/e57_frozen_config.json` from DEV only (8,900 items; scores sha256 3cd25c03...): anchor temperature 3.0 (NLL grid), member temperatures unchanged, tau = 0.6157 (dev median of the anchor's calibrated max-prob), same rule as E48.

## History disclosed first
Mistral-7B-Instruct-v0.3 was tried first and dropped on dev data alone (it scored below every member; `e56_mistral_precondition_failed.md`); no confirmation item was scored with it. Gemma was then chosen for strength, from public benchmark knowledge, with the dev check below as the gate (anchor must beat every member on dev). That is one anchor dropped and one kept; both are in the record.

## Prompt note (model-specific, recorded)
Gemma-2's chat template rejects a system role, so the instruction line SYS0 is folded into the user turn; the template's BOS is stripped from the text because the tokenizer adds it at encode time (avoids double BOS). Token-check mismatches on dev: 0. Other anchors/members use the shared E24 prompt unchanged.

## Dev evidence disclosed before scoring (so the expectation is on record)
Dev accuracy: Gemma anchor 58.84%, members 45.64 / 42.55 / 40.78, 3-small calibrated average 47.85, full 4-model pool 57.09 (below the anchor), frozen cascade 58.56 in-sample (**0.28 pp below the anchor**). The strength gate passes (anchor beats every member) but the pool already sits below the anchor, as with Qwen2.5-7B. I therefore **expect P1 to fail**. The run is done to complete the transfer picture, not because success is expected.

## Data and status of the items
E48's 10,624 items and E49's 4,920 items were already consumed for the Llama-anchor claim. This is a different claim (another anchor), frozen before this anchor scored them, but the item sets are not fresh; any positive result carries that caveat.

## Hypotheses (all pre-set)
- **P1 (E48 items):** micro accuracy of cascade minus anchor alone; 95% paired cluster-bootstrap CI (clusters language|subject, 2,000 draws, seed 5). Success iff lower bound > 0 and point >= +1.0 pp. Otherwise "not met", reported as such.
- **P2 (E49 items):** same contrast, descriptive (underpowered by design), label rule as E49.
- Secondaries (descriptive, 95% CI, no multiplicity claim): cascade minus random cascade (seed 47), minus full pool, minus 3-small probability average; query rate; parameters touched (anchor 9.2B, members 9.8B).
- Not claimed regardless of outcome: anything about other anchors, verification, cost-matched single models.

## Failure handling
Non-finite logits abort. A failed P1 is reported as failed and not rerun. If P1 and P2 both fail, the paper's statement becomes: the cascade gain was shown for one anchor (Llama-3.1-8B) and did not transfer to two stronger-or-equal anchors (Qwen2.5-7B, Gemma-2-9B), whose own accuracy already matches or exceeds the full pool; the Mistral anchor was too weak to test the question.
