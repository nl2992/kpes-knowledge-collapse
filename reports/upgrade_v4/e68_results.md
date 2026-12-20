# E68 results (run 2026-12-20; protocol e68_protocol.md frozen before running)

Code experiments/e68_regime_map.py, output experiments/e68_regime_map.json, 33,035 controlled ensembles (4 benchmarks, 3 split seeds, k in 3,5,8, up to 150 per scheme).

## E68A matched small versus frontier pools
On the 1,434 questions common to both LRB pools (aime, gpqa, livecodebench, livemathbench), with the small pool sampled to 12 models (400 draws) to match the flagship size, top-k plurality at k=3,5,8:

| k | pool-absence share, small12 | flagship | suppression share, small12 | flagship |
|---|---|---|---|---|
| 3 | 0.64 | 0.55 | 0.24 | 0.31 |
| 5 | 0.64 | 0.55 | 0.31 | 0.35 |
| 8 | 0.64 | 0.55 | 0.35 | 0.41 |

Reading. Pool absence is the largest term in both populations once questions and pool size are matched. The headline contrast (suppression dominant in the small pool, pool absence dominant in the frontier pool) therefore reflects the question mix of each full pool more than frontier status. Frontier models lower the absolute pool-absence rate (7.3 versus 19.3 percent of questions) but leave its share of error similar.

## E68B controlled ensembles
Within bins of mean member accuracy (width 0.03), ensembles with the top-tercile imbalance have higher retention than those with the bottom-tercile imbalance. Mean difference in retention (three splits, pooled bootstrap interval over ensembles):

| benchmark | k=5 | k=8 |
|---|---|---|
| HELM MMLU | +0.025 [0.024, 0.026] | +0.033 [0.032, 0.035] |
| LRB small | +0.050 [0.048, 0.051] | +0.018 [0.017, 0.020] |
| LRB flagship | +0.010 [0.008, 0.012] | +0.002 [0.002, 0.005] |
| CulturalBench | +0.005 (splits) | +0.011 (splits) |

Raw scheme means at k=5 (HELM): matched-capability retention .859, one-strong-plus-weak .815 (lower mean accuracy), same-family .876, cross-family .855, low-dependence .816, high-dependence .859.

## Criteria
S1 (as written, retention lower with imbalance by at least 0.03): not met. The sign is the opposite one, and the 0.03 magnitude is reached in two of eight cells (HELM k=8, LRB small k=5). The reproducible regime is that, at equal mean accuracy, ensembles of equally capable and more strongly error-correlated models retain less of what they cover than ensembles with one stronger member.
S2 (sign constant over splits, interval excluding zero): met for HELM, LRB small and CulturalBench at both k; flagship k=8 straddles zero across splits.
S3 (prediction): met. The prespecified regime model (capability, imbalance, dependence, family diversity, k) has lower mean absolute error than the accuracy-only model in 3 of 4 leave-one-benchmark-out tests (HELM .0230 vs .0232, flagship .022 vs .069, CulturalBench .046 vs .050; LRB small .039 vs .028 is the exception) and in 10 of 10 leave-one-family-out tests on HELM (for example llama .0138 vs .0197, mistral .0129 vs .0205).

Tree branch. "Partially": a reproducible regime structure exists and transfers, with a sign opposite to the protocol's expectation. The claim is limited to this regime description. Capability imbalance does not by itself explain suppression, because at equal mean accuracy it is associated with higher retention.

## Disclosure
Ensembles share models and questions, so intervals over ensembles understate dependence. Sign consistency over splits and benchmarks is the main evidence. The direction in S1 was fixed before the run and is reported as unmet.

Correction (ARIS round 3). CulturalBench point estimates average within-split contrasts and the printed intervals pool splits, so the two are not comparable there; the sign over splits is the evidence. HELM leave-one-benchmark-out margins are small (.0230 vs .0232) and LRB small is worse (.039 vs .028).
