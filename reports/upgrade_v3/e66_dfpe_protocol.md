# E66 DFPE reimplementation on the LLMRouterBench pools (FROZEN 2026-12-16, before any embedding or outcome)

Post hoc: earlier results on these pools are known. A reimplementation from the published description (papers/pdf/dfpe2026.pdf, sections 3 and 4.3, appendix A), on a different benchmark and model pool; not the authors' code, so no statement about their reported numbers.

## Fixed choices
- Pools: small (20 models, 18 datasets) and flagship (12 models, 7 datasets), same questions as E08. Subject = dataset.
- Splits: `grouped_split` seeds 0-4 (80/20 per dataset), as E08. Fingerprints, accuracies, threshold, clusters and weights use the calibration part only.
- Encoder: all-MiniLM-L6-v2, revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41, through `transformers`: mean pooling over the attention mask, L2 normalisation, 256 word pieces (the model's default). Input is the full `raw_output`, so long reasoning traces are represented by their opening. Empty outputs are embedded as the empty string.
- Fingerprint: mean embedding of a model's calibration responses in the subject.
- DBSCAN, cosine distance, epsilon 1e-4. The paper gives no `min_samples`; we use 1, so no point is noise and an isolated model is its own cluster.
- Threshold: the q-quantile (linear interpolation) of the pool's calibration accuracies in the subject. Models at or above it survive. Each cluster's representative is its most accurate survivor (ties: overall calibration accuracy).
- Weights exp(beta x subject accuracy), normalised; weighted vote over answer strings; unparseable answers do not vote; exact ties to the member with the best overall calibration accuracy; an answer is scored by that member among those giving it (as in E08).
- Main setting q = 0.05, beta = 5 (paper's optimum). Sensitivity: q = 0.5, beta = 7, epsilon = 1e-3 (paper's "balanced" setting). Nothing else is tuned.

## Reported
- Accuracy (question-weighted, mean over seeds) and its difference from: best single model; all-model plurality; all-model exp weighting by subject accuracy, beta 5 (DFPE without clustering and filtering); top-8 plurality; top-8 `subject_exp_weighted`.
- Three-way error split of DFPE's selected set (pool absence, selection omission, suppression).
- Mean number of clusters and of selected models per subject. If nearly every model is its own cluster, the fingerprint step is inactive; that is reported, not tuned away.
- 95% intervals: shared-question Poisson bootstrap, 2,000 draws, seed 20261216.
- The analysis is run once. Any rerun after seeing output is stated here with its reason.
