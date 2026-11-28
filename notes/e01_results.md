# E1 results: HELM MMLU (2026-11-28)

**Data.** HELM MMLU per-question predictions were rebuilt from HELM's public GCS bucket (`scripts/fetch_helm_mmlu.py`), because the LFS file in the Kim et al. repo now returns 404. That gives 80 models; 79 cover all 14,042 test questions (jamba-1.5-mini is missing one subject).
**Loader check against Kim et al.:** per-model accuracy matches for 70/71 of their models (max |diff| 0.0002). On 300 sampled pairs, agreement-when-both-wrong correlates 0.9999 with their table, and the mean is 0.600 for both (their "60%" headline).

**Method.** For subsets S of size k, we compare the empirical P(all wrong) with (i) independence and (ii) the pairwise max-entropy (Ising) model, which matches every marginal and pairwise joint error rate. The IPF fit was checked against an independent dual (L-BFGS) solver and agrees to 1e-5. Each k uses 1,000 random subsets plus top-k and pairwise-diverse subsets. CIs come from a question-level bootstrap (100 resamples, refitting the max-ent model each time) on 30 random subsets plus all special subsets.

| k | median R_emp | median R_pair | median R_emp / R_pair (q10–q90) | subsets with ratio > 1 | bootstrap CI entirely < 1 | R_emp / independence |
|---|---|---|---|---|---|---|
| 3 | 0.101 | 0.105 | 0.957 (0.943–0.979) | 0.6% | 89% | 6.2× |
| 5 | 0.063 | 0.072 | 0.874 (0.847–0.910) | 0% | 100% | 63× |
| 8 | 0.041 | 0.050 | 0.809 (0.768–0.856) | 0% | 100% | 2,400× |

Top-k by accuracy (k = 8, mean accuracy 0.86): R_emp 0.040 vs R_pair 0.049 (ratio 0.82). Pairwise-diverse subsets behave like random ones (median ratio 0.80 at k = 8). The ratio does not depend on how many model families are in the subset (|corr| ≤ 0.10).

## Reading
1. **Errors are hugely non-independent.** At k = 8, all models fail together 2,400× more often than independence predicts. This is the known correlated-errors result, now confirmed at the level of joint failure.
2. **Higher-order structure is real and significant, but in the opposite direction to our hypothesis.** The pairwise max-ent model *over*-predicts collective failure, and the gap grows with k (−4% at k = 3, −19% at k = 8). On MMLU, then, pairwise analyses overstate shared blind spots; they don't hide them.
3. **Against the Phase-1 go/no-go:** criterion (a), "pairwise underestimates R(S)", **fails** on HELM MMLU. Criterion (b) (robust group-level selection) has not been tested yet (that's E4).

## Likely explanation and next checks
- **Latent difficulty.** A one-factor model (IRT / Rasch: one ability per model, one difficulty per question) creates pairwise correlations that an Ising model turns into too much "all fail" mass. Next step: fit a 2PL IRT model and compare its predicted R(S). If IRT fits R_emp, the right baseline for a higher-order claim is IRT, not pairwise, and any "beyond pairwise" claim has to beat it.
- **Subject-level heterogeneity.** Repeat per MMLU subject and per group. Under-prediction could still occur *within* specific subjects or cultural groups, which would fit the group-robust (Direction B) story better than a global claim.
- **Label noise.** MMLU has known label errors that inflate R_emp. Rerun on a cleaned subset (e.g. MMLU-Redux) to check that the ratio isn't an artefact.
- **Other pools.** LLMRouterBench and CulturalBench, where the knowledge is more heterogeneous than MMLU.

Artifacts: `experiments/e01_summary.json` (tracked); `experiments/results/e01/{subsets,bootstrap}.parquet` (local).
