> **Superseded 2026-12-04 (flagship rows).** The LRB-flagship numbers below include SimpleQA, whose records hold the grader verdict, not an answer. Corrected values: see README.md, `reports/external_audit_2026-12-04.md` and `experiments/e08_summary_llmrouterbench_flagship.json` (suppression share 39% at k=8; plurality .634 vs best single .665; no majority-suppression claim for the flagship pool).

# Pivoted Paper 3: claims under review (ARIS auto-review-loop, revised for round 2)

**Working title:** *Present but Outvoted: Unavailability vs Suppression in LLM Ensembles*
**Venue:** ACL 2027 special theme track (Homogenization and Knowledge Collapse), long paper. ARR deadline 4 Jan 2027.
**Type:** an analysis paper with a light aggregation method.

## Claims (revised wording after round 1)
- **C1, diagnostic only.**
  - On HELM MMLU, model errors are strongly dependent: at k = 8 the joint-failure rate is ~2,400× what independence predicts. The joint-failure rate lies **between** a fitted pairwise max-ent model (which over-predicts it) and a one-factor 2PL IRT model (which under-predicts it). No subject shows *statistically significant* excess over both; six subjects have point estimates above both, but each pairwise CI includes 1.
  - This is a descriptive check of how much higher-order structure exists. It is not evidence about the *cause* of homogenisation. Correlated LLM errors per se are established by Kim et al. (2025); our addition is the joint-failure bracket.
  - → `notes/e02_e05_results.md` (R1), `experiments/e01b_r1_summary.json`
- **C2.** On HELM, top-k-by-accuracy selection loses 10.7–17.4 pp worst-subject oracle coverage at k ≥ 3 against the reported coverage selector. That selector is the better of exact and greedy coverage on test, so its CIs are conditional on the choice. This does **not** replicate on either LRB pool.
- **C3.** Minimax selection over groups (KPES-2/3, plus pooled and regularised variants) did not consistently beat pooled baselines.
  - Evidence is descriptive: **worst-group instability, and calibration–test gaps consistent with selection overfitting.** On HELM the calibration–test gap of the minimum is +4.0 to +12.3 pp for KPES-2 and its blend (Saturate +2.4 to +10.6) and −1.8 to +3.1 pp for pooled selectors.
  - The calibration-worst subject is the test-worst in only 0–60% of seeds. That subject itself does not collapse on test (e.g. 0.778 on calibration → 0.812 on test for KPES-2 at k = 3); a different subject becomes the minimum.
  - These are held-out *questions* within represented groups, not held-out groups.
  - Under scarce calibration (E5; HELM, natural sampling, n_cal = 50/100/250, k = 5/8), pairwise-diverse beats KPES-2 with shared-question CIs below 0. At k = 3 the gap is smaller and not always significant (n_cal = 50: −2.3 [−5.8, +0.9]).
- **C4.**
  - Suppression (a selected model was right, the aggregate was wrong) grows with k. It is the majority of top-k + plurality error at **k = 8 on all three benches** (54–63%), and on HELM already at k = 5 (55%). It is 47–48% at k = 5 on the LRB pools.
  - On HELM it explains why coverage-selected ensembles lose voted accuracy.
  - Its mechanism depends on pool and answer format:
    - multiple choice: 74–95% outvoted by a shared wrong letter;
    - small-pool code at k = 8: 42% outvoted, 36% fragmented, 22% tie lost;
    - flagship code: 100% tie lost;
    - small-pool math: 60% outvoted.
- **C5.**
  - Competence-aware aggregation (per-group competence weighting, stacking) recovers plurality's damage on LLMRouterBench. It beats the **best single model** overall at k = 8: +4.0 pp [3.3, 4.6] (small pool) and +6.0 pp [5.2, 6.9] (flagship).
  - It does **not** beat the best single model or pool routing on worst-group accuracy. The flagship stacker actually *lowers* the worst group by 1.8 pp [−3.2, −0.2] relative to the best single model: an explicit overall-vs-worst-group trade-off.
  - Shared-dataset sensitivity: on the 4 datasets shared by both LRB pools, there is no detectable advantage over top-k + plurality, while some gains over the best single model remain (+2.4 pp [1.0, 3.9] for small-pool competence weighting). The gains are sensitive to dataset composition.
  - On HELM, named contrasts at k ≥ 3 gain at most about 0.3 pp over top-k + plurality. The exploratory, test-selected maxima are +0.66 pp (k = 2) and +0.43 pp (k = 8).
  - Positioned against LLMRouterBench (Li et al., 2026), which studies oracle gaps and model recall: our contribution is the measured selection–aggregation trade-off and its group-level consequences.

## What changed since round 3
- **Paper numbers corrected:**
  - The coverage gain now names the exact contrasts: 10.7 / 15.1 / 17.4 pp for the best selector, and a 3.0–19.2 pp range across selectors.
  - "2,400×" is now described as the median over sampled 8-model subsets.
  - The E5 significance statement is restricted to HELM natural sampling, n_cal 50–250, k = 5/8.
  - The held-out-subject result is stated as similar observed coverage.
- **Suppression mechanism stated per pool and format** (small-pool code 42/36/22; flagship code 100% tie lost; small-pool math 60% outvoted).
- **Wording:** "most" → "part"; the HELM k ≥ 3 qualifier is in the abstract; the conclusion is reframed.
- **Methods appendix:** pools, datasets, aggregator settings, selector details, the KPES-2 exhaustive-search caveat (k ≤ 3 only), and the E1 bootstrap exception.
- **Layout fixes:** table overflows; the main aggregation table now sits before the references.

## What changed since round 2
- Shared-question CIs for the retained E2/E4/E5 contrasts: `experiments/shared_ci_e02_e05.py`, `experiments/shared_ci_e02_e05*.json`, and the notes section "Shared-question bootstrap for the retained E2/E4/E5 contrasts". E5 replicate SEs are now marked descriptive.
- Shared-4 wording fixed (C5).
- C3 reframed as descriptive. The test coverage of the calibration-worst group is reported, and the blend's inner split seed is aligned (`experiments/e04_optimism.py`).
- C1 wording fixed; HELM qualification and the flagship worst-group decline stated (C5).
- Paper draft started: `paper/main.tex`, compiled to `paper/main.pdf`.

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
