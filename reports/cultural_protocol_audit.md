# CulturalBench protocol audit (P1), 2026-12-03

Protocols differ by model group: the four OpenAI models generate one letter per question in batches of 25 (JSON schema, low reasoning effort; `e07_culturalbench_codex.py`); the six open models are scored one question at a time by the highest next-token logit among A-D after "Answer: " (`e07_culturalbench_local.py`).

Letter distributions (`experiments/e10_cultural_letter_bias.json`; gold distribution A .536, B .207, C .154, D .103):

| Group | Total variation distance from gold letter distribution |
|---|---|
| OpenAI models | 0.002 - 0.020 |
| Qwen2.5-3B, Qwen3-1.7B | 0.117, 0.132 |
| Qwen2.5-1.5B, Phi-4-mini | 0.214, 0.224 |
| SmolLM2-1.7B, OLMo-2-1B | 0.318, 0.339 (SmolLM2 answers D for 42%) |

Reading: the weak models have strong letter preferences, so some shared wrong letters (the "outvoted by a shared wrong letter" mechanism, 88% of suppressed answers at k=8) may be position bias, not shared knowledge. This is not quantified. Test needed: permute option order for each question with the three cached local models (Phi-4-mini, Qwen2.5-3B, Qwen3-1.7B; other open models were deleted for disk) and for a GPT model subsample, then recompute suppression type shares. The protocol difference (batch generation vs logits) is also confounded with provider.

## Option-order permutation result (run `experiments/e10_option_permutation.py`)

Four cached open models (Qwen2.5-1.5B, Qwen2.5-3B, Qwen3-1.7B, Phi-4-mini) scored under all four cyclic rotations of the options; same prompt and next-token-letter scoring. Output: `experiments/e10_option_permutation.json`. Raw logits are in `data/raw/culturalbench/responses/permuted/` (gitignored).

- Individual models are position sensitive. Accuracy by rotation: Qwen2.5-1.5B .570 to .622; Qwen2.5-3B .643 to .687; Qwen3-1.7B .538 to .573; Phi-4-mini .619 to .706. Majority over rotations: .626, .686, .590, .704. Only 48 to 66% of questions get the same content answer in all four rotations.
- Shared wrong answers follow content, not position. For pairs both wrong and agreeing on the wrong option in the original order, both repeat that option's content in 44.1% of rotated presentations (rotations 1 to 3, mean over 6 pairs) and repeat the same displayed letter in 5.9%. Independent re-picking of one wrong option would give about 11%.
- An earlier version of the script reported same-letter and same-content agreement within a rotation. Those are identical by construction (both models see the same layout), so that statistic was dropped.

Limits: four of the six open models (the others' weights were deleted for disk space), no GPT permutation (the OpenAI models were run through the Codex CLI), one prompt, and cyclic rotations only. Capability and protocol are still confounded with provider.
