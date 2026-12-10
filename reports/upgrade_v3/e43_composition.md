# E43 composition-aware selection — small cached-logit pass (development; experiments/e43_composition.py -> e43_composition.json)

Pool: 5 models with cached INCLUDE logits (Qwen2.5-1.5B, Qwen2.5-3B, Qwen3-1.7B, Phi-4-mini, SmolLM3), E24+E29 samples; selectors fit on dev only, evaluated on test (micro accuracy; no clustered CI computed, so differences below ~1-2 pp should be treated as noise). Choose k = 3 of 5 (10 triples). Temperatures fit on dev.
Selectors: top-k by single accuracy, greedy coverage, aggregation-aware accuracy, J = .5 coverage + .5 accuracy (alpha = .5), family-balanced (best per family: Qwen / Phi / Smol).

Result: four of five selectors pick the same triple (Qwen2.5-3B, Phi-4-mini, SmolLM3) under both aggregators; the aggregation-aware accuracy selector picks (Qwen2.5-3B, Qwen3-1.7B, SmolLM3) under plurality only. Test accuracy:
| Aggregator | chosen triple (4 selectors) | aggregation-aware pick | all 10 triples: mean [min, max] | best single by dev |
|---|---|---|---|---|
| plurality | .528 (coverage .744, suppression .216) | .536 (coverage .736, suppression .201) | .518 [.503, .536] | .515 |
| calibrated prob avg | .538 (coverage .744, suppression .206) | same | .522 [.510, .538] | .515 |

The dev-selected triple is also the best triple on test under the prob average (and within .008 of the best under plurality), so on this pool selection has almost no headroom to exploit: the spread across all triples is about 3 pp, and the extra pick under plurality gained +0.75 pp from lower suppression, which is within noise at this test size. Selection mainly matters relative to the worst triples (.503), not relative to the standard choice.

Limitations: only 5 models, one benchmark, no cost term (beta = 0 since members are similar in size), no verification-aware selector (verifiers carried no information in E39), dynamic ensemble growth (WP4.2) not tested. This neither supports nor refutes a composition-selection contribution; a larger pool (LLMRouterBench has more models) is needed before claiming anything.
