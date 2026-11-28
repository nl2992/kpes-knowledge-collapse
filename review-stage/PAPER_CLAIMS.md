# Pivoted Paper 3: claims under review (ARIS auto-review-loop)

**Working title:** *Present but Outvoted: Unavailability vs Suppression in LLM Ensembles*
**Venue:** ACL 2027, special theme track (Homogenization and Knowledge Collapse), long paper. ARR deadline 4 Jan 2027.
**Type:** an analysis paper with a light method (aggregation, "KPES-4").

## Claims (each must be backed by the files listed)
- **C1, homogenisation diagnostic (E1).** LLM errors on MMLU are far from independent: at k = 8, all models fail together ~2,400× more often than independence predicts. Real joint failure falls between a pairwise max-ent model, which over-predicts it, and a one-factor 2PL IRT model, which under-predicts it. No MMLU subject shows joint failure above both models (CI > 1). → `notes/e01_results.md`, `notes/e02_e05_results.md` (R1), `experiments/e01b_r1_summary.json`
- **C2, accuracy-based selection hides worst-group knowledge (E2).** On HELM, top-k by accuracy loses 10.7–17.4 pp worst-subject oracle coverage against coverage selection at k ≥ 3. This does not replicate on LLMRouterBench, in either the small or the flagship pool. → `experiments/e02_summary*.json`
- **C3, group-robust *selection* does not generalise (E4/E5, negative).** Minimax selection over groups (KPES-2/3) overfits the worst calibration group. A pooled pairwise-diversity baseline is more robust. → `experiments/e04_summary*.json`, `experiments/e05_summary*.json`
- **C4, the main error is suppression (E8).** Suppression means a selected model was right but the aggregate was wrong. At k ≥ 5 it is the majority of ensemble error on all three benches (47–63% of top-k + plurality error). It explains why coverage-selected ensembles lose voted accuracy on HELM. → `notes/e08_results.md`
- **C5, competence-aware aggregation recovers suppressed answers where competence varies by domain (E8).** On LLMRouterBench, per-group competence weighting and a stacked logistic aggregator beat top-k + plurality by +2.5 pp (small pool) and +11.1 pp (flagship pool) overall at k = 8, with worst-group gains of +7 to +9 pp (BCa CIs exclude 0). On HELM the gains are ≤ 0.7 pp. → `experiments/e08_summary*.json`

## Fix attempts already made (before round 1)
- **Pooled and regularised KPES-2** (discipline groups; a blend with pairwise diversity, λ chosen on a split inside calibration). Results: `notes/e02_e05_results.md` → "Fix attempts".
- **A discipline-aware stacker** (`stacked_discipline`).
- **The LRB flagship pool** (12 frontier models).
- **Two bugs found and fixed:** the bootstrap overall statistic, and free-form answer correctness. See the erratum in the notes.

## Code
`src/kpes/{protocol,dependence,irt,decompose,aggregate}.py`, `src/kpes/select/{baselines,competitors,robust}.py`, and `experiments/e0*.py`. Tests are in `tests/` (15 pass).

## Known limitations (declared)
- MMLU label noise caps virology coverage at 0.873.
- The Turkmen baseline is adapted (multi-way answers, plurality vote instead of MAP).
- LRB groups are whole datasets.
- The E5 rerun with the fixed overall-CI code is in progress; its worst-group numbers are unaffected.
