# Method v1 protocol: order-crossed calibrated fusion against matched-compute self-ensembling

Status: DRAFT (not frozen). Freeze only after the E95 pilot passes; fill K, weights, temperatures, gate threshold and revisions, then commit before any confirmatory logit.

## Models
unsloth/gemma-2-9b-it-bnb-4bit (anchor), unsloth/Qwen2.5-7B-Instruct-bnb-4bit, unsloth/Llama-3.1-8B-Instruct-bnb-4bit. Revisions pinned at freeze.
(Qwen3-8B is a development-only candidate for the anchor, step P3; not yet tested.)

## Fitting data
The 8,900 INCLUDE development items only, all three option orders: per-model temperatures, non-negative global log-pool weights, K, gate threshold (anchor median confidence).

## Confirmatory data
experiments/e96_build_confirm.py, IDs and SHA-256 in experiments/method_v1_items.json: 12,905 items, 12 languages (TUMLU-mini without Turkish, KMMLU, GreekMMLU, EusExams eu, IndoCareer).
No model in this project has scored them. Every model scores three option orders (original and two hash-derived rotations).

## Hypotheses
Co-primary, both must pass (95% two-sided lower bound above 0): H1 crossed fusion minus anchor single pass; H2 crossed fusion minus anchor over K orders.
Secondary (Holm): H3 crossed minus same-order fusion; H4 retention among covered items, fusion minus plurality; H5 gated minus full, non-inferiority margin 0.5.
H6: mean H2 gain in the lowest-accuracy quarter of languages, non-inferiority margin 1.0 (descriptive interval).

## Analysis
experiments/e97_confirm_analysis.py, run once after all scoring finishes. Language-stratified bootstrap over language x subject clusters, 10,000 draws.
Sensitivity: t interval and sign-flip test on the 12 language means; if they disagree with the bootstrap, claims are limited to these languages.
Dry run with shuffled labels passed on 2026-12-22.

## Stop rules
Pilot fails: no confirmatory scoring, no method claim. Token-check mismatch or more than 0.5% unscorable: stop before looking at accuracy. No interim accuracy.
Scoring unfinished on 2026-12-29: report as incomplete, no dataset swap. H1 passes and H2 fails: fusion beats one pass but not matched compute, which is not a method win.
No further benchmark or subset is tried after a failure.
