# E52 learned gate (EXPLORATORY; cached scores, no new generation)
`experiments/e52_learned_gate.py` -> `e52_learned_gate.json`. Question: can a gate trained on development data close part of the ~10 pp gap between the max-prob gate and the oracle gate (E50)? Gate features use the **anchor only** (sorted calibrated probabilities, margin, entropy, anchor letter one-hot), so the gate itself costs nothing extra. Trained once on the 8,900 development items (E45/E31 cache): logistic regression and gradient boosting predicting "anchor wrong", and gradient boosting regressing the gain (full-pool correct minus anchor correct). Configurations were fixed in the script before looking at test numbers; then applied once to E48 and E49. Both sets were already used for the primary confirmations, so this is descriptive, not a new confirmation.

Difference from the frozen max-prob gate at the same query rate (pp, 95% cluster CI):
| Rate | Gate | E48 | E49 |
|---|---|---|---|
| 25% | logistic (wrong) | +0.35 [0.00, +0.70] | +0.41 [-0.02, +0.87] |
| 25% | boosting (gain) | +0.57 [+0.13, +1.09] | +0.12 [-0.61, +0.79] |
| 54% | logistic (wrong) | -0.15 [-0.34, +0.03] | +0.02 [-0.20, +0.24] |
| 54% | boosting (gain) | -0.25 [-0.72, +0.23] | +0.26 [-0.47, +1.04] |
| 75% | boosting (gain) | -0.35 [-0.75, +0.06] | +0.22 [-0.47, +0.89] |
(full grid, including the boosting-"wrong" gate, in the JSON.)

## Reading
- No learned gate beats the max-prob gate consistently. Differences are mostly within +-0.4 pp, nearly all CIs include 0, signs flip between datasets and rates, and only the E48 25%-rate boosting-gain cell excludes 0 (+0.57), which I treat as chance among ~24 comparisons.
- The oracle gap (~10 pp) is therefore **not** closable with anchor-only confidence features of this kind: anchor errors are largely not predictable from the anchor's own output distribution. A better gate would need new information (e.g. agreement with small members, which costs the queries the cascade is trying to avoid, or an external verifier, which E39/E45 showed adds nothing for small verifiers).
- Consequence for the paper: the "weak gate / headroom to the oracle" point stays a descriptive limitation; do not promise a learned-gate method. No change to the frozen primaries.
