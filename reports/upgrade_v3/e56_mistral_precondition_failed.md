# E56 (Mistral-7B-Instruct-v0.3 as third-family anchor): precondition failed on DEV; not scored on any confirmation set (2026-12-11)

Anchor choice was fixed before scoring (different family, assumed weaker than Llama-8B but strong enough to be an anchor). Dev scoring (8,900 items, 0 token-check mismatches, rev d5f62388) shows the assumption was wrong in the other direction:

| model (dev, 8,900 items) | accuracy % |
|---|---|
| Qwen2.5-3B | 45.64 |
| Phi-4-mini | 42.55 |
| SmolLM3-3B | 40.78 |
| **Mistral-7B (anchor candidate)** | **40.36** |
| 3 small, calibrated prob-average | 47.85 |
| full 4-model pool | 48.48 |
| frozen cascade (in-sample) | 44.98 |

Mistral is below every member. The programme's question is whether a *strong* anchor consulted against small members helps; with a weakest-model anchor a cascade win over the anchor would be uninformative (it would mostly show that adding better models helps a weak one), and the cascade sits 3.5 pp below the plain full pool. No E48/E49 item was scored with Mistral and none will be: running it would manufacture an easy P1 "success" with no bearing on the claim. Decision made on dev data only; dev scores kept (`experiments/results/e56/dev.json`, `experiments/e56_frozen_config.json`). Next candidate: a stronger different-family anchor (Gemma-2-9B-it, 4-bit), chosen from public benchmark knowledge, with a dev-only strength check before any confirmation scoring (anchor must beat every member on dev).
