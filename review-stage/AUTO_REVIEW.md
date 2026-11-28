# ARIS auto-review-loop log (run 2026-11-28_run01)

- Reviewer: Codex CLI 0.171, `gpt-6.1-sol`, reasoning effort `xhigh` (the skill's medium-difficulty default), one resumed thread. This is the same `codex exec` / `codex exec resume` path as ARIS's `mcp-servers/codex-exec` bridge; the MCP server itself is not registered in this Claude session.
- Rubric: HKUSTDial Supervisor-Skills (`idea-evaluator`, `tech-paper-template`), with a lenient ACL theme-track bar as the user asked.
- Stop rule: score ≥ 6 with verdict ready/almost, or MAX_ROUNDS = 4, or the score stops improving.

## Round 1 — Score 6.5/10, verdict: almost (2026-11-28 13:24, thread 01a22361-5633-7630-bb98-8c128da0f890)

First attempt (11:26) hit the Codex usage limit; retried after reset.

### Raw reviewer response (verbatim)

Score: 6.5/10
Verdict: almost

This is a credible ACL theme-track **analysis paper with a light aggregation component**. The HELM coverage–accuracy tradeoff is supported, the negative selection results are useful, and E8 reports substantial LRB improvements over plurality. I found no fatal obstacle to that framing. The remaining weaknesses concern evaluation, attribution, and claim scope.

The five-dimension assessment is: Higher **6**, Faster **5**, Stronger **5**, Cheaper **5**, Broader **6**. Effectiveness has evidence; robustness depends on the reference; speed and cost advantages are unmeasured. The two LRB pools extend the analysis but are not independent benchmarks.

Remaining weaknesses, ranked by severity:

1. **The headline robustness gains largely reverse damage caused by plurality.** At k = 8, the small-pool winner’s worst-group accuracy is **36.98%**, exactly matching the best single model. The flagship winner reaches **25.00%**, below the best single model’s **26.85%**. Its overall improvement remains meaningful: **65.06% versus 59.07%** for that single-model baseline. These results support improved aggregation, but not yet superior worst-group protection.

   **Minimum fix:** Include the existing best-single results beside E8, then add calibration-selected best-model-per-group routing and subject-specific exponential weighting on the same ensembles. The latter is especially relevant because Cohen et al.’s *DFPE* (2026) already uses subject-specific competence weights; the implemented `AccuracyWeighted` baseline uses overall accuracy. Full DFPE reproduction is unnecessary for this analysis-paper framing. [DFPE](https://aclanthology.org/2026.findings-eacl.282/)

2. **Answer coding still merges distinct answers and can transfer correctness between them.** [data.py:100](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/src/kpes/data.py:100) lowercases predictions and keeps only their first 500 characters. I checked the raw JSON: on HumanEval, **110/164 questions** contain distinct outputs merged by truncation, and **51/164** contain merged correct and incorrect outputs. `answer_correct` then accepts a code if any model carrying it was correct. This is an evaluation defect, although its observed scope does not establish that the headline gains disappear.

   **Minimum fix:** Preserve complete, case-sensitive code outputs; rebuild answer codes; and rerun the affected LRB aggregation summaries. For inconsistent cached scores on identical outputs, retain the selected representative’s recorded score or report a simple exclusion sensitivity. Everything needed is cached.

3. **The confidence intervals do not account for repeated questions, and reported winners are selected on test results.** [protocol.py:148](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/src/kpes/protocol.py:148) resamples each seed or replicate independently. E5 repeats the same test questions across ten calibration draws per seed; E8’s test splits also overlap. BCa does not remove that dependence. Separately, [e08_aggregation.py:111](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e08_aggregation.py:111) chooses the best combination using test accuracy. Calibration-only fitting is correct, but the winner’s interval is not an independent confirmation of that choice.

   **Minimum fix:** Recompute headline intervals using shared question-level bootstrap weights across every appearance of each question. Report fixed, named method contrasts, with the maximum-over-methods results explicitly exploratory. There is no need to repeat every experiment.

4. **The proposed explanation for the HELM–LRB difference is plausible but not isolated.** Model pools, datasets, answer formats, and group definitions change together. In particular, distinct correct programs fragment voting support; losing a tie between different strings is not necessarily being outvoted by a shared wrong answer. The small and flagship LRB pools also cover different dataset sets.

   **Minimum fix:** Split suppression into **wrong-answer wins versus ties**, and report recovery by dataset and answer format. Compare the pools on their shared datasets as a sensitivity check. If the explanation remains mixed, describe competence heterogeneity as a supported hypothesis rather than an established cause. This preserves the descriptive finding.

5. **The claims need narrower wording and clearer positioning against existing work.**

   - **C1 is supported as a diagnostic:** the empirical joint-failure rate lies between the fitted pairwise and one-factor IRT predictions. It does not establish training-induced homogenization or knowledge loss. Correlated LLM errors are already established by Kim, Garg, Peng, and Garg’s *Correlated Errors in Large Language Models* (2025). [Paper](https://proceedings.mlr.press/v267/kim25e.html)
   - **C2 is supported on HELM**, with the stated LRB non-replication.
   - **C3 supports a negative comparison**, but “overfits the worst calibration group” needs direct calibration–test evidence. These are held-out questions within represented groups, not held-out subjects.
   - **C4 is numerically overstated:** at k = 5, suppression is **47.6%** on LRB small and **47.0%** on flagship. A majority across all three settings holds at **k = 8**.
   - **C5’s gains over plurality are present in the summaries**, subject to the evaluation corrections above. Li et al.’s *LLMRouterBench* (2026) already studies oracle gaps and model-recall failures; the distinction here should be the measured selection–aggregation tradeoff and its group-level consequences. [Paper](https://arxiv.org/abs/2601.07206)

   **Minimum fix:** Correct C4 immediately; qualify C1 and C5; and either add a small calibration–test optimism analysis for C3 or write “minimax selection did not consistently outperform pooled baselines.” The pooling and regularization attempts already justify retaining KPES-2/3 as negative findings.

I would not submit the current claims unchanged. The required work is a bounded cached-output evaluation pass and reframing; it does not require a stronger new method or new model inference. No files were modified.
