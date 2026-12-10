# E46 availability/suppression in two capability regimes (development; CPU; experiments/e46_regime_decomposition.py -> e46_regime.json)

INCLUDE E24+E29+E30 (8,900 items, 30 languages). Coverage = at least one member's argmax is correct (availability); suppression = coverage - aggregator accuracy; accuracies from the leave-languages-out folds in E45. Member accuracies (unfitted argmax): Qwen2.5-3B 45.64, Phi-4-mini 42.55, SmolLM3 40.78, Llama-3.1-8B 49.55.

| Pool | Coverage % | Unavailable % of items | Aggregator | Acc % | Suppression pp | Suppression share of error % |
|---|---|---|---|---|---|---|
| 3 small | 70.40 | 29.60 | plurality | 46.22 | 24.18 | 45.0 |
| | | | prob. average | 47.47 | 22.93 | 43.7 |
| | | | KPES-R | 47.72 | 22.69 | 43.4 |
| 3 small + Llama-8B | 77.24 | 22.76 | plurality | 49.54 | 27.70 | 54.9 |
| | | | prob. average | 50.94 | 26.29 | 53.6 |
| | | | KPES-R | 51.09 | 26.15 | 53.5 |

Findings (dev, descriptive; no intervals computed here): adding a stronger member raises availability by 6.8 pp (unavailable share falls from 29.6% to 22.8% of items) but suppression grows by 2.0-3.5 pp, so the suppression share of remaining error rises from about 44-45% to 53-55%. The identification problem becomes a larger share of error as the pool gets stronger, consistent with the paper's central claim, and KPES-R recovers only ~1.5-2 pp of the 26-28 pp suppressed in both regimes. This is one dataset, one added model, a single aggregator family; it supports "more capability shifts error from availability to suppression", not a general law.
