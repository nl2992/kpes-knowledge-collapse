# ARIS review request: BLEnD confirmation-study preregistration

Read-only. Do not modify any file. Reviewer: Codex gpt-6.1, medium reasoning effort. Be adversarial but keep proposals in scope (research workflow, cooperating operator, no hash-binding schemes, no speculative machinery). Say plainly what is correct.

## What to read
- `reports/blend_preregistration.md` (the design under review)
- `experiments/e12_blend_manifest.py`, `experiments/blend/manifest.csv`, `experiments/blend/input_hashes.json` (frozen item manifest)
- `experiments/e12_blend_score.py` (scoring script, not yet run)
- `paper/main.tex` for context (analysis paper "Present but Outvoted"; headline: coverage selection raises worst-subject oracle coverage on HELM MMLU while lowering plurality accuracy; capability and cost controls; CulturalBench replication)
- `reports/cultural_protocol_audit.md`, `reports/scoring_audit.md`

## State
The preregistration is committed and pushed (commit 270674c). No BLEnD inference has been run: calibration scoring is pending and test logits are unopened. Eight models are planned (Qwen2.5-1.5B, Qwen2.5-3B, Qwen3-1.7B, Phi-4-mini, SmolLM2-1.7B, OLMo-2-0425-1B, granite-3.3-2b, Falcon3-3B), scored by next-token letter logit, one question per input.

## Questions
1. **Primary contrast.** Greedy coverage vs top-k accuracy at k = 5, macro-country oracle coverage and plurality accuracy, success = Delta C >= +3 points with lower CI > 0 and Delta A <= -1 point with upper CI < 0. Any flaw in the thresholds, the macro-country estimand, the template-cluster Poisson bootstrap (198 test templates) or the "primary family" multiplicity rule?
2. **Analyst degrees of freedom still open** before inference: variant choice, split seed, exclusion rule (.35 calibration accuracy), selector tie-breaking, aggregator hyperparameters, family-aware robustness. What should be pinned now?
3. **Leakage.** Is splitting by template (`<qtype>-<num>`) enough? Are there other shared structures (the same answer strings reused across countries as distractors, near-duplicate questions across templates)?
4. **Pool adequacy.** Three Qwen models plus five other families. Is the capability-matching rule (spread <= 10 points, >= 4 models, >= 3 families, chosen on calibration only) likely to be satisfiable and meaningful? Should a different rule be fixed now?
5. **Interpretability traps.** Contamination (BLEnD public since 2024), distractors being other countries' answers (the correct option is always the question country's answer), letter-logit scoring on small models, the mechanism analysis "whose answer won". Anything that would make the result uninterpretable?
6. **Recommendations** that can still be made without breaking the freeze (the freeze is the committed design plus manifest; amendments must be recorded as dated addenda, not silent edits).

Return: a score-free verdict (sound / sound with fixes / flawed), then ranked findings with the minimal fix for each.
