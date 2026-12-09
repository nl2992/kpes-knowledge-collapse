# E31 (KPES 2.0 step 1): can recovery be separated from destruction? (2026-12-09, development analysis, CPU, cached logits)
Data: INCLUDE E24 + E29 + E30 pooled (8,900 items, 30 languages, fixed ensemble Qwen2.5-3B / Phi-4-mini / SmolLM3). All three test sets were inspected earlier, so this is development, not confirmation. Nested leave-languages-out: 5 outer language folds; R3p scores on training languages are out-of-fold (4 inner folds); gates trained on those and evaluated on held-out languages. Code experiments/e31_diagnose.py, numbers experiments/e31_diagnosis.json.

| Quantity (held-out languages) | Result |
|---|---|
| R3p as deployed (override when p1 - p0 > 0): recovered / destroyed vs plurality | 691 / 558 (net +133 changes; micro +1.6 pp, per fold +0.4 to +3.0) |
| Always override with the best challenger (reference) | 1,807 / 2,520 (micro -8.0 pp) |
| AUROC, recovery vs destruction among changed items: R3p score difference | 0.649 (folds 0.63-0.67) |
| Same, logistic second stage on 18 features (calibrated member probs, margins, entropies, group competence, supports) | 0.648 |
| Same, gradient boosting (depth 2) | 0.643 |
| Micro gain over plurality after second-stage gating: logistic / boosting / threshold on p1-p0 | +1.4 / +0.7 / +1.4 pp (R3p ungated +1.6) |

Decision rule from the plan (AUROC at least 0.70 with positive net gain): NOT met. The positive net gain exists (it is the known +1.5 pp), but the second-stage features add no discrimination beyond the score R3p already has: AUROC .65 for all three, and gating does not beat R3p. Over the all-always-override reference the stacker is already doing most of the work; the remaining harmful overrides (558 of 1,249 changes, 45%) are not separable with these features, so the hypothetical 85%-retained / 50%-prevented gate is not supported by this evidence. Features not yet tried: dependence-aware (pairwise error correlation) and disagreement-pattern history features, per-language reliability, extra model inference (verification).
