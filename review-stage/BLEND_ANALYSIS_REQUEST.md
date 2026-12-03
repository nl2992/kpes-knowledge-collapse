# ARIS review request: BLEnD analysis script and pool change (before test scoring)

Read-only. Do not modify files. Reviewer: Codex gpt-6.1, medium. Adversarial but in scope (research workflow, cooperating operator, no hash-binding schemes).

State: calibration logits exist for 5 models (Qwen2.5-1.5B, Qwen2.5-3B, Qwen3-1.7B, Phi-4-mini, SmolLM3-3B); test logits are NOT scored. Read `reports/blend_preregistration.md` (incl. Addenda 1 and 2), `experiments/e12_blend_analysis.py`, `experiments/e12_blend_score.py`, `experiments/e12_blend_analysis_calibration_primary.json` (a 2-fold template-held-out dry run on calibration items, not a result), `src/kpes/aggregate.py`, `src/kpes/select/baselines.py`.

Questions:
1. Bugs in `e12_blend_analysis.py`: wrong statistic, wrong indexing after model exclusion/restriction, bootstrap not shared across paired quantities, delta of worst/lower-quartile computed incorrectly, mechanism or repeatability definitions deviating from Addendum 1, aggregator selection leakage.
2. Does the script implement Addendum 1 items 1-6 faithfully? List deviations.
3. Pool change (Addendum 2: five cached models, k = 3 primary, matched pool = whole pool): does it undermine the primary contrast or the matched-capability claim? In the dry run greedy and pairwise pick the same set, and coverage-selection did not raise coverage; is that a code artefact or a real property of the pool?
4. Anything to pin before test scoring, as a dated addendum, that does not change the manifest.
Return: verdict (sound / sound with fixes / flawed), ranked findings with the minimal fix, and what is correct.
