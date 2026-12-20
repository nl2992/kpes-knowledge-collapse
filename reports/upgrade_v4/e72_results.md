# E72 results, cached-feature version (run 2026-12-20; protocol e72_protocol.md frozen before running)

Code experiments/e72_information_sets.py, output experiments/e72_information_sets.json. INCLUDE, 8,900 items, 6,546 pairs, override rate 29.4 percent, oracle gain (all recoveries) 20.3 percent of items.

| information set | AUROC single-correct | AUROC overridden | net gain % items | gain minus stacker [95% CI] | headroom captured |
|---|---|---|---|---|---|
| stacker (deployed) | .649 | .555 | 1.49 | 0 | 7.4% |
| I0 stacker probabilities | .647 | .540 | 1.46 | -0.03 [-0.32, 0.24] | 7.2% |
| I1 + member support | .646 | .534 | 1.37 | -0.12 [-0.40, 0.20] | 6.8% |
| I2 + member probability moments | .650 | .555 | 1.60 | +0.10 [-0.33, 0.53] | 7.9% |
| I3 + entropy and margin | .649 | .548 | 1.35 | -0.15 [-0.54, 0.36] | 6.6% |
| I4 + group accuracies | .649 | .550 | 1.51 | +0.01 [-0.46, 0.52] | 7.4% |

Criteria. Not met. No information set reaches 15 percent of the oracle headroom (best 7.9 percent) or +1 pp over the stacker (best +0.10 pp, interval includes zero). Each set adds less than 0.5 pp over I0, so the cached member-level features carry no incremental information about recovery versus destruction beyond the stacker probabilities. The I5 set (an LLM judge reading the question) needs new inference and was not run.

Tree branch. Exploratory development evidence only. These logistic gates were trained on cached first-stage scores that were not regenerated inside each outer training partition (E31 does regenerate them), so the nesting is incomplete. Under this gate the five feature sets add no detectable incremental predictive gain and leave about 92 percent of the 20.3-point headroom unrecovered. Stronger estimators and untested signals remain open.
