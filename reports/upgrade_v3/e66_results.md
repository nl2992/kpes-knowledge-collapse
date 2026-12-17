# E66 DFPE reimplementation: results (2026-12-16)

Protocol: e66_dfpe_protocol.md (frozen before embedding; run once, no reruns). Numbers: experiments/e66_dfpe.json; distance diagnostic added after the results: experiments/e66_distances.json.

- Clustering merged no models in any split, dataset or setting (closest pair 0.0012 cosine distance; epsilon 1e-4 and 1e-3). DFPE reduced to quantile filter plus exponential accuracy weighting. Epsilon was not retuned.
- Accuracy, small / frontier: main 74.2 / 64.0; balanced 75.8 / 65.7; best single 71.4 / 66.5; top-8 plurality 72.8 / 63.4; whole-pool subject-exp 74.1 / 63.9.
- Both settings stay below the best single model on the frontier pool.
- The balanced setting on the small pool beats the best single model by 4.4 [3.6, 5.1], above the paper's 4.0 (coverage + subject competence). Reported as a sensitivity result only.
- Not the authors' code, benchmark or pool: says nothing about their reported numbers.
