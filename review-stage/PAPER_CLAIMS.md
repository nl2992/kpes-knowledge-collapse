# Pivoted Paper 3: claims under review (ARIS auto-review-loop, revised for round 2)

**Working title:** *Present but Outvoted: Unavailability vs Suppression in LLM Ensembles*
**Venue:** ACL 2027 special theme track (Homogenization and Knowledge Collapse), long paper. ARR deadline 4 Jan 2027.
**Type:** an analysis paper with a light aggregation method.

## Claims (revised wording after round 1)
- **C1, diagnostic only.**
  - On HELM MMLU, model errors are strongly dependent: at k = 8 the joint-failure rate is ~2,400× what independence predicts. The joint-failure rate lies **between** a fitted pairwise max-ent model (which over-predicts it) and a one-factor 2PL IRT model (which under-predicts it). No subject shows excess over both.
  - This is a descriptive check of how much higher-order structure exists. It is not evidence about the *cause* of homogenisation. Correlated LLM errors per se are established by Kim et al. (2025); our addition is the joint-failure bracket.
  - → `notes/e02_e05_results.md` (R1), `experiments/e01b_r1_summary.json`
- **C2.** On HELM, top-k-by-accuracy selection loses 10.7–17.4 pp worst-subject oracle coverage against coverage selection at k ≥ 3. This does **not** replicate on either LRB pool.
- **C3.** Minimax selection over groups (KPES-2/3, plus pooled and regularised variants) did not consistently beat pooled baselines.
  - Direct evidence: its calibration worst-group coverage is optimistic by +5.8 to +12.1 pp on HELM (pooled selectors: −1.8 to +3.1 pp).
  - The calibration-worst subject is the test-worst subject in only 0–60% of seeds.
  - These are held-out *questions* within represented groups, not held-out groups.
  - → `notes/e02_e05_results.md` ("Fix attempts", "C3 evidence"), `experiments/e04_optimism*.json`
- **C4.**
  - Suppression (a selected model was right, the aggregate was wrong) grows with k. It is the majority of top-k + plurality error at **k = 8 on all three benches** (54–63%), and on HELM already at k = 5 (55%). It is 47–48% at k = 5 on the LRB pools.
  - On HELM it explains why coverage-selected ensembles lose voted accuracy.
  - Its mechanism depends on answer format:
    - multiple choice: mostly outvoted by a shared wrong letter;
    - code and math: mostly lost ties or fragmented correct support.
- **C5.**
  - Competence-aware aggregation (per-group competence weighting, stacking) recovers plurality's damage on LLMRouterBench. It beats the **best single model** overall: +4.0 pp (small pool) and +6.0 pp (flagship) at k = 8, CIs exclude 0.
  - It does **not** beat the best single model or pool routing on worst-group accuracy.
  - The gains vanish on the 4 datasets shared by both LRB pools.
  - On HELM nothing beats top-k + plurality by more than 0.3 pp.
  - Positioned against LLMRouterBench (Li et al., 2026), which studies oracle gaps and model recall: our contribution is the measured selection–aggregation trade-off and its group-level consequences.

## What changed since round 1
See `notes/e08_results.md`, sections "Changes made in response to ARIS round 1" and "Headline", plus `git log`:
- best-single and pool-routing references;
- DFPE-style subject-exp weighting and group routing;
- full case-sensitive answers with representative scoring;
- a shared-question bootstrap;
- fixed named contrasts, with the test-selected best marked exploratory;
- suppression types by format;
- the shared-dataset sensitivity run;
- the C3 optimism analysis;
- C1, C4 and C5 reworded.

## Code
`src/kpes/{protocol,dependence,irt,decompose,aggregate}.py`, `src/kpes/select/{baselines,competitors,robust}.py`, and `experiments/e0*.py`. Tests: 16 pass.

## Known limitations
- MMLU label noise caps virology at 0.873 coverage.
- The Turkmen baseline is adapted.
- LRB groups are whole datasets, and the two LRB pools cover different datasets.
- The O6 criterion is a max over 20 candidates per k (descriptive).
