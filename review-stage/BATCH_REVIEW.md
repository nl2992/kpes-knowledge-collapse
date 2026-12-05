**Overall verdict:** E14-S is a sound sensitivity design with incomplete reporting plumbing; E16 v2 needs revisions before execution; the paper edits largely preserve the argument, with a few qualifier and reference fixes.

Read-only review completed. No models ran and no files changed.

**1. E14-S — conditional pass**

The prefix/candidate change correctly addresses the contextual-tokenisation problem. All five cached vocabularies contain distinct space-prefixed A–D tokens, and the code asserts the full contextual check for every presentation. However, only the existing Qwen2.5-1.5B natural output confirms a complete pass: **0/30,720 mismatches**. An all-five pass is not yet established.

The variants retain the same chat-template logic, thinking setting, bf16, left padding, batch size 8 and `logits_to_keep=1`. Removing the trailing space also changes the length-sort order and potentially batch composition; that follows from the prefix change rather than a separate batching change.

Keeping the E12-selected ensembles **and calibration tie-breaking ranks** frozen is appropriate: this estimates sensitivity of the fixed ensemble pipeline. It does not validate ensemble selection under natural scoring or repair E12. The reporting rule avoids post-hoc rescue, provided “H1 flips” includes losing the ≥20-singleton feasibility gate.

Ranked minimal fixes:

1. **Complete the promised diagnostics.** [e14_analysis.py](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e14_analysis.py:81) computes the existing hypothesis statistics but never compares variants. Add prediction-change rates, singleton gains/losses/overlap and per-model accuracy. Report the frozen H1 gate explicitly.
2. **Validate `E14_VARIANT`.** Both scripts treat every value other than `"frozen"` as natural, including typos and empty strings. Accept only `frozen` or `natural`. Correct natural metadata’s unconditional `"deviation": "D1"` label; record the variant explicitly. See [scorer](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e14_score.py:21).
3. **Finish the existing hash procedure before analysis.** Natural output directories and analysis filenames are correctly separated, but the promised `e14_natural_logit_hashes.txt` is absent, and neither script creates it. The current metadata hash covers keys, not logits. Generate the specified logit-file hashes once scoring finishes.
4. **Clarify the cap’s unit.** 38,400 is correct for model–presentation inputs. At batch size 8, that is **4,800 batched forward calls** across five models. It is a separate allowance from original E14. Cached revisions currently match original E14, although `cached_revision()` resolves the current cache reference rather than enforcing equality with original metadata.

**2. E16 v2 — revise before execution**

A bounded second feasibility pilot is reasonable. Keeping strict equality primary, requiring human audit and stopping after another failed pilot are sound. The v2 text explicitly leaves execution unauthorised.

Ranked minimal fixes:

1. **State the revised budget explicitly.** The worst-case output allowance becomes **9,600 tokens**, twice v1’s 4,800, plus longer few-shot inputs. Specify whether the 15-minute limit still applies, its timing boundary and how incomplete country coverage affects the gate. V1 completed only 190/200 questions; doubling output length does not establish feasibility.
2. **Freeze the actual examples and prompt.** The promised examples are not yet listed. Exclude shared question/template IDs across countries, not merely the 200 sampled rows, to avoid translated counterparts revealing pilot answers. Specify example selection before another run.
3. **Keep containment diagnostic and human-adjudicated.** Containment disagreement alone cannot estimate equality’s false-negative rate: negated answers, lists and incidental substrings can match. Freeze boundary/numeric handling and audit false positives separately. Korean and Ge’ez should not automatically receive unrestricted substring matching simply because of script.
4. **Implement v2 separately from v1 outputs.** The current [pilot runner](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e16_pilot.py:47) still uses zero examples, 24 tokens, no generation-time newline stop and the original output path. Preserve v1 outputs, retain thinking-disabled decoding, and implement the revised stopping and budget rules before execution.

The human audit remains an unmet gate. A successful second pilot would establish mechanics and scoring feasibility, not sufficient singleton support for the full five-model study.

**3. Paper page-limit edits — pass with minor fixes**

No unresolved source references or duplicate labels were found across `main.tex` and `tables_appendix.tex`. The existing build log reports no undefined references; its auxiliary file places Discussion on page 8. Moved cultural controls, BLEnD details and cost results remain accessible through appendix pointers. The main H1 statement retains its tokenisation caveat.

Ranked minimal fixes:

1. **Restore the cost-result qualifier locally.** [main.tex:201](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:201) retains overall gains but drops the worse-worst-dataset qualification preserved in the introduction and appendix. Add “while trailing on worst-dataset accuracy,” and retain “selected on calibration.”
2. **Qualify the H2 contribution consistently.** [main.tex:55](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:55) says greedy selection adds mostly unreliable coverage without the scoring-convention qualification attached to H1. Add a short qualifier.
3. **Correct the introduction’s cost pointer.** At [main.tex:56](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:56), the cost claim points to `sec:cultural`; its supporting details now live in `sec:cultext`.
4. **Preserve the exact preregistration criterion.** The shortened BLEnD paragraph at [main.tex:218](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:218) omits “at \(k=3\), each interval excluding zero.” Restore that phrase so the main-text criterion matches the appendix.