# E39 verification pilot — protocol (frozen 2026-12-09, before any scoring)

**Status: development only.** All INCLUDE E24/E29/E30 items were inspected earlier (see current_state_audit.md); nothing here is confirmation.

Population: the 6,546 pairs in `experiments/e31_pairs.npz` (items where a challenger exists; pooled 3-model ensemble Qwen2.5-3B / Phi-4-mini / SmolLM3). Pilot sample: 1,500 pairs drawn uniformly at random (numpy seed 0, no replacement) from all 6,546. Primary prespecified AUROC population: pairs where exactly one of {plurality, challenger} is correct (the "single-correct" population); secondary: the subset the deployed R3p overrides (dp>0). Reference values on the same definitions: .649 / .555 (E31).

Verifiers (local logit scoring, bf16, no generation, no API spend): Falcon3-3B-Instruct (cross-family, non-member), granite-3.3-2b-instruct (cross-family, non-member), Qwen2.5-1.5B-Instruct (same family as member Qwen2.5-3B, for the V7 contrast). Llama-3.1-8B 4-bit is BLOCKED: `bitsandbytes` is not installed; installing needs approval.

Methods per pair per verifier (5 forward passes): V1 independent Yes/No for a0 and for a1 (score = logit Yes - logit No); V2 blind pairwise a0-first and V3 = both orders (score = logit A - logit B, averaged with order flip); V5 independent re-solve with the standard 4-option prompt (score = log-prob of a1 minus a0). Prompts never contain votes, counts or which answer is plurality.

Hard cap: 25,000 forward passes in total (3 x 1,500 x 5 = 22,500 planned). Cache: every response cached; a rerun makes zero new calls. Empty/non-finite outputs raise.

Endpoints (dev, descriptive, no thresholds tuned on the full sample for reporting): (1) AUROC for recovery vs destruction on the primary population, per method, with item-cluster bootstrap CI; (2) incremental AUROC over the E31 dp score (logistic on [dp, verifier score], leave-language-out folds); (3) net gain R-D over N when overriding by verifier-only and by combined score at a threshold chosen on out-of-fold data; (4) position bias = AUROC/mean difference between orderings; majority-preference bias = mean V1 score for a0 vs a1; (5) cost in forward passes relative to the ensemble (3 passes per item).

Decision rule (set before looking): a verifier "provides incremental information" if the combined model's primary-population AUROC exceeds the dp-only AUROC by >= .03 with the lower cluster-bootstrap bound > 0. If no verifier does, follow Branch D (do not retune the same verifier).

## Amendment 1 (2026-12-09, after the three-verifier result; user approval in chat: "Yes, run it")
Adds one stronger verifier, unsloth/Llama-3.1-8B-Instruct-bnb-4bit (non-member, cross-family; `bitsandbytes` 0.50.2 installed with approval), same 1,500 pairs, same prompts, same 5 passes/pair, same analysis and the same decision rule (incremental AUROC >= .03 with lower CI > 0). Cap raised for this run only: +7,600 passes (smoke 100 + 7,500), cumulative 30,200; the earlier 25,000 cap covered the first three verifiers. This is a deviation recorded in advance of scoring; it was added because the small verifiers could not answer the stronger-verifier question, not because of any peeking at Llama outputs (smoke outputs only checked for finiteness). No other changes. Local GPU only, no API spend.

Run note (Amendment 1): the Llama run stalled for ~40 min on its last ~295 passes (longest prompts; GPU memory 7.9/8.2 GB, likely spilling). I killed it with 7,205 of 7,500 responses cached and resumed the remaining 295 with batch size 2 instead of 8. bf16 padding can move logits slightly, so these last items were scored at a different batch size than the other 7,205; disclosed here, as in E37.
