# Method loop (started 2026-12-22): turn the audit paper into a method paper, steered by ARIS

Branch: `method-loop`. `submission-2026-12` and `main` stay at the submittable analysis paper until the method paper beats it.

## Goal
A positive, confirmed method result: an ensemble method that keeps what small models know and a stronger model lacks.

## Rules
1. Positive comes from design: fair fights the method can win, one primary hypothesis, adequate power, the method that development data favours frozen before scoring.
2. Measured numbers stay. A null or negative is reported as such and triggers a change of method, never a change of analysis.
3. Protocol in `reports/method_v1/` is written and committed before any confirmation item is scored. Confirmation items are untouched by every earlier experiment.
4. ARIS (Codex CLI, gpt-6.1-sol, effort high, read-only) reviews adversarially. It is not told which outcome is wanted. Implement every prescription that is feasible here; log any skipped with the reason.
5. Human-only items go to the user as an HTML form. No purchases, no Codex credits.
6. Paper style rules and the 8-page body apply. Polish and review after prose changes.

## Stop
ARIS verdict "ready"; or experiments frozen 2027-01-01 and manuscript 2027-01-03 (ARR 2027-01-04); or a block only the user can clear.
If the confirmation fails and no fallback remains, the submission is the analysis paper on `main`.

## Loop step (each wake-up)
Read this file. If an ARIS review is running, wait for its marker. Otherwise take the first open prescription, implement it, test, commit, log it below. When all are done, send ARIS the next round.

## Log
- 2026-12-22 Codex rate limited until 2026-12-26 17:00. Round 1 by Opus stand-in (METHOD_REVIEW1_OPUS.md): P0 rejected, Design A (order-crossed fusion) adopted.
- 2026-12-22 P1 partly: E94 clusters fixed (E49 by sample_id; gains over anchor Llama +2.76 [1.32, 4.21], Qwen +0.93 [0.08, 1.79], Gemma +0.20 [-0.37, 0.77]). GPU is held by another project's Ollama server (not ours, do not stop it).
- 2026-12-22 P2 scripts written: experiments/e95_order_pilot.py (--model gemma|qwen|llama --wait), e95_pilot_analysis.py. NEXT: run the three scorers one after another in the background with --wait, then the analysis; GO/NO-GO decides P4 onward.
- 2026-12-22 P4 done (no model run): experiments/e96_build_confirm.py, method_v1_items.json (IDs, removals, SHA-256); text in ignored data/raw/method_v1/. TUMLU Turkish excluded. EusExams items without a label dropped. Still waiting on the GPU for P2. NEXT non-GPU: P5 dry run of the analysis with shuffled labels, then draft reports/method_v1/protocol.md (freeze only after the pilot).
- 2026-12-22 P5 done: e97_confirm_analysis.py dry run (shuffled labels) passes. e98_confirm_score.py written (refuses to run unless the protocol says Status: FROZEN). Draft protocol in reports/method_v1/protocol.md. All non-GPU work before the pilot is complete; remaining: P2 (GPU), P3, P6 freeze, P7, P8, P9 audit, P10/P11.
