# E14-S: tokenization-consistent scoring sensitivity (protocol v1, 2026-12-04)
Purpose: the mock review (Codex, 2026-12-04) named the waived token check (deviation D1) as the main soundness risk of the BLEnD results: tokenisation can change predictions, singleton sets and the conditioning sets. E14-S re-scores the same 640 items and 12 presentations with a prefix that passes the contextual check.

## Design (frozen before scoring)
- Same sample (`experiments/blend/e14_sample.csv`), same rotations and prompt wordings, same five models and pinned revisions, bf16, same frozen k=3 ensembles (top-k {Qwen2.5-3B, Qwen3-1.7B, SmolLM3-3B}; greedy {Phi-4-mini, Qwen2.5-3B, SmolLM3-3B}); no re-selection, since selection used E12 calibration scored under the old convention.
- Only change: the prefix ends "Answer:" (no trailing space) and the four candidate tokens are the single tokens " A", " B", " C", " D". The contextual check (prompt + letter tokenises as prompt + that token) is asserted for every presentation and letter and must pass for all, else the run aborts.
- Cap: 640 x 12 x 5 = 38,400 forward passes, a separate stage from E14; outputs in `data/raw/blend/e14_natural/`, hashed into `experiments/blend/e14_natural_logit_hashes.txt` before analysis.
- Analysis: `E14_VARIANT=natural python experiments/e14_analysis.py`, identical code and rules, output `experiments/e14_analysis_natural.json`.

## Cap unit
38,400 model-presentation inputs = 4,800 batched forward calls at batch size 8, a separate allowance from the original E14 stage. Cached revisions are those recorded in the E14 metadata; the meta files of both variants are compared before analysis.

## Reporting rule (no post-hoc rescue)
Report H1, H2, H3 under the same frozen thresholds and the same intervals. Also report: the share of (item, member, presentation) predictions that change relative to E14; the change in reliable-singleton membership (items gained and lost, overlap); calibration-free model accuracy per model. A verdict that differs from E14 is reported as such; losing the 20-singleton feasibility gate counts as H1 flipping. Variant comparison diagnostics come from `experiments/e14_natural_compare.py`. If H1 flips, the paper states that the E14 H1 result is not robust to the scoring convention. The primary E14 results stay as the preregistered result; E14-S is a labelled sensitivity analysis.
Limits: E12 calibration and the BLEnD primary results (E12) remain under the old convention; E14-S does not re-select ensembles.
