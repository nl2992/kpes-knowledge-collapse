# E54 free-form multilingual arm: results (2026-12-11); protocol e54_free_form_protocol.md (frozen before generation; Implementation notes 1-2), analysis run once (e54_analysis.json)

200 BLEnD short-answer items (16 countries, local-language questions, 12-13 per country; item IDs repeat across countries so keys are country|id), 5 local models, one greedy generation each, strict normalised phrase equality as the primary match rule. Clusters for CIs: numeric template id.

**Validity gate: FAILED.** Gate = at least 4 of 5 models at >= 10% strict match (met: 4 of 5; Phi-4-mini 9.0%) AND fewer than 3 countries at zero for the pooled plurality (not met: Assam, Ethiopia, Northern Nigeria at 0). Per the protocol the arm is a **feasibility result only**; no claim about suppression in free-form answers is made.

| Model | Strict match % | Contain (secondary) % | Truncated % |
|---|---|---|---|
| Qwen2.5-7B (4-bit) | 20.0 | 20.0 | 1.0 |
| Llama-3.1-8B (4-bit) | 26.5 | 27.0 | 2.5 |
| Qwen2.5-3B | 18.5 | 15.0 | 0.5 |
| Phi-4-mini | 9.0 | 18.0 | 42.0 |
| SmolLM3-3B | 20.5 | 17.0 | 1.0 |

Phi-4-mini's strict rate is depressed by long answers (42% hit the 48-token cap before a newline; containment 18.0%), so its strict number is a format artefact, not a knowledge measure.

Descriptive pool numbers (n = 200; 95% template-cluster CIs in the JSON): coverage of all five 39.0% [32.2, 45.6]; plurality accuracy 26.5% [20.3, 33.1], equal to the best single (Llama 26.5%). Of 147 plurality errors in the five-model pool, 25 (17.0%) are suppressed (some member matched) and 122 (83.0%) unavailable; for the three small models 13.4% suppressed; for the two strong models 15.6%. Coverage by country (any model matches): US 83%, UK 75%, China 69%, Indonesia 54%, ..., Ethiopia 0%, Assam 8%, Northern Nigeria 8%.

## Reading and limits
- In free-form answers under strict matching, **unavailability dominates** (83% of plurality error), the opposite of the multiple-choice diagnosis (39-63% suppression). Because strict matching under-credits correct answers and the gate failed, this is **not** evidence that suppression is small in free-form settings: a model's valid answer that is not an exact alias counts as unavailable. It does show that, with small local models, most BLEnD answers are simply not produced.
- Plurality equals the best single model: no ensemble gain in this setting, consistent with weak coverage.
- Cross-language comparison is invalid without human annotation (not available); n per country is 12-13; one greedy generation per item, so no reliability claim. The old rule (drop E16 if v2 fails) was overridden by the user's explicit request, recorded in the protocol.
- What a stronger version would need: human-validated matching, a larger item sample, sampled generations (reliability), and models with real coverage of the low-resource languages (Ethiopian, Assamese, Hausa).
