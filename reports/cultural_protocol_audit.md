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
