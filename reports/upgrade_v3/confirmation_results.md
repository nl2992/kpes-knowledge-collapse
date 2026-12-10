# E48 confirmation results (2026-12-10) — frozen protocol + Amendment 1; analysis run once (experiments/e48_analysis.py -> e48_analysis.json)

Data: 10,624 never-scored INCLUDE items (5 unseen languages + 8,024 unseen questions in seen languages). Method frozen before scoring (e47_frozen_config.json): Llama-3.1-8B anchor; small members queried when anchor calibrated max-prob < 0.444. Paired cluster bootstrap (language|subject), 2,000 draws. Scoring notes: scorer process died once and was resumed from its cache (Phi-4-mini at 7,400 of 10,624); token-budget batching; Phi-4-mini's argmax leans to option B (46%), as an inherent model bias, not investigated further.

| Method | Accuracy % |
|---|---|
| Llama-8B anchor alone | 48.36 |
| 3-small plurality | 46.42 |
| 3-small calibrated prob. average | 47.23 |
| random cascade (same query rate) | 49.39 |
| full 4-member pool | 49.67 |
| **cascade** | **49.76** (queried small members on 54.3% of items; cost 0.748 of the full pool; dev query rate was 50%) |

| Prespecified contrast (pp) | Estimate | CI | Level | Verdict |
|---|---|---|---|---|
| **P1 cascade - anchor alone** | **+1.39** | [+0.55, +2.28] | 95% | **success rule met** (lower bound > 0 and point >= +1.0) |
| U: unseen languages only | +1.81 | [+0.17, +3.99] | 95% | consistent (descriptive) |
| Q: unseen questions only | +1.26 | [+0.36, +2.19] | 95% | consistent (descriptive) |
| S1 cascade - random cascade | +0.37 | [-0.40, +1.12] | 98.75% | not shown (CI includes 0; dev gave +0.87) |
| S2a cascade - 3-small prob. average | +2.52 | [+1.48, +3.61] | 98.75% | positive |
| S2b cascade - 3-small plurality | +3.33 | [+2.23, +4.57] | 98.75% | positive (>= +2 pp) |
| S3 cascade - full pool | +0.08 | [-0.48, +0.63] | 98.75% | non-inferior at -0.5 (lower bound -0.48, barely) |
| S4 lower-quartile language, cascade - anchor | -0.30 | [-3.20, +3.54] | 98.75% | **non-inferiority NOT established** (interval far wider than the -1.0 margin) |

## What this supports, and what it does not
- Supported (same benchmark family, unseen questions and languages): adding the three small models to the Llama-8B anchor, queried on about half the items, improves accuracy by +1.39 pp [+0.55, +2.28] over the anchor alone at 0.75x the full pool's compute, and +3.3 pp over the small-model plurality. The dev estimate (+1.39) replicated exactly in the point estimate.
- Not supported: that the confidence **gating** matters. The cascade is statistically indistinguishable from querying a random half (+0.37 [-0.40, +1.12]) and from the full pool (+0.08). The gain comes from the extra members, not from recovery/destruction-aware selection; the S1 contrast is underpowered (dev effect would need ~11,800 items).
- Not established: lower-quartile-language non-inferiority (S4 failed as prespecified; the data are uninformative, not reassuring).
- Cost-matching caveat: the cascade uses ~13.3B parameters per item against the anchor's 8B; no stronger single model exists locally at that budget, so "beats the strongest cost-matched baseline" is NOT shown in the strict sense; P1 shows the extra compute pays for itself relative to the anchor.
- Scope: same benchmark family (INCLUDE), one anchor, small members <= 3.8B. Not shown: other benchmarks, other anchors, any verification mechanism, suppression-reduction or headroom-capture targets (not computed for this method).
