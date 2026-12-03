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

## Round 2 — Score 7.5/10, verdict: almost (2026-11-28, same thread)

Fixes implemented before this round: commit 0a32eb0.

### Raw reviewer response (verbatim)

Score: 7.5/10
Verdict: almost

The substantive round-1 fixes are implemented. I verified the full answer strings, representative scoring, shared-question bootstrap in E8, new routing and weighting references, suppression categories, and exploratory labels. The cached arrays contain the reported **8 / 16 inconsistent-output clusters**.

The main results survive: at k = 8, the named methods improve overall accuracy over best-single by **3.97 pp [3.32, 4.60]** on LRB small and **6.04 pp [5.19, 6.85]** on flagship. The narrower negative selection claim is also supported. These are sufficient ingredients for a realistic ACL theme-track analysis paper; a stronger new method is unnecessary.

On the five dimensions: Higher **7**, Faster **5**, Stronger **5**, Cheaper **5**, Broader **6**. The contribution is primarily empirical diagnosis and effectiveness. Robustness improvements remain limited, and speed/cost gains are unmeasured. I find no fatal flaw in the revised analysis-paper framing.

Remaining weaknesses, ranked:

1. **The uncertainty repair stops short of E2/E4/E5.**  
   [e02_e04_selection.py:98](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e02_e04_selection.py:98) and [e05_ncal.py:107](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e05_ncal.py:107) still call the independent-per-replicate bootstrap. E5 additionally reports replicate standard errors despite repeated test questions. Thus E8’s intervals are repaired, but earlier significance statements still need attention. This does **not** invalidate their point estimates.

   **Minimum fix:** Recompute the paper’s retained E2/E4/E5 contrasts with shared question weights using cached indicators. Alternatively, retain E5 as descriptive point estimates and remove its inferential claims. There is no need to rerun the entire selection grid.

2. **The shared-four sensitivity is useful, but its interpretation still overreaches.**  
   C5 says “the gains vanish,” immediately after discussing gains over best-single. Yet the shared-four small-pool competence method still gains **2.44 pp [0.99, 3.90] over best-single**. What disappears is its advantage over **top-k + plurality**.

   Also, restricting the benchmark happens **before splitting, selecting, and fitting**. Consequently, the sensitivity changes both the evaluation mix and the fitted pipeline. The notes’ conclusion that the large gains “therefore come from” unshared datasets is stronger than this experiment establishes.

   **Minimum fix:** Write: “On the shared-four restriction, the named methods show no detectable advantage over top-k + plurality; some gains over best-single remain.” Describe this as sensitivity to dataset composition. Remove the categorical attribution to unshared datasets. No additional experiment is required.

3. **C3 now has useful evidence, but “optimism” should remain a descriptive statistic.**  
   Comparing calibration and test minima combines selection effects, unequal sample sizes, and changes in the minimizing group. Your stored same-group measurement illustrates this: for HELM KPES-2 at k = 3, calibration-worst coverage is **77.8%**, that same group reaches **81.2%** on test, while the independently identified test minimum is **65.7%**. The 12.1-point gap therefore does not mean the calibration-worst subject itself deteriorated.

   **Minimum fix:** Say the results show “worst-group instability and calibration–test gaps consistent with selection overfitting.” Keep the same-group figures beside the minima. Also align or explicitly distinguish the blend’s inner split seed: the optimism script defaults to zero, whereas the original selection experiment passes the outer seed.

4. **A few remaining claim sentences are literally inaccurate or understate the tradeoff.**

   - C1 should say **“No subject shows statistically significant excess over both.”** Six subjects have point estimates above both models.
   - “On HELM nothing beats top-k + plurality by more than 0.3 pp” needs qualification. The exploratory results include approximately **+0.66 pp at k = 2** and **+0.43 pp at k = 8**. “Named contrasts at k ≥ 3 yield at most approximately 0.3 pp” matches the intended statement.
   - The flagship stacker’s worst-group result is a **decline**, not merely an absence of improvement: **−1.76 pp**, with the shared-bootstrap interval below zero.

   **Minimum fix:** Correct these sentences and state the flagship overall–worst-group tradeoff explicitly.

The remaining work is a short inference-and-writing pass on cached outputs. The negative shared-four result and failed minimax variants are acceptable findings for this paper; they do not require another method-development cycle.

## Round 3 — Score 7.5/10, verdict: almost (2026-11-28 ~19:40, same thread)

First attempt (14:16) hit the Codex usage limit; rerun after reset. Fixes before this round: 2bd4a0d, 88993c4, b79b2aa.

### Raw reviewer response (verbatim)

Score: 7.5/10
Verdict: almost

The round-2 fixes are implemented. The retained E2/E4/E5 contrasts now share bootstrap weights across repeated questions; C3 reports the same-group comparison; the blend seed is aligned; and the shared-four interpretation is appropriately qualified. The held-out-subject evaluation also implements the stated protocol.

The main aggregation numbers and generated appendix cells match the JSONs. The research supports an ACL theme-track analysis paper, with no remaining fatal flaw in that framing. The draft introduces several reporting errors and visible layout problems that should be fixed before submission.

The five-dimension assessment remains: Higher **7**, Faster **5**, Stronger **5**, Cheaper **5**, Broader **6**. Its strength is empirical diagnosis, rather than a broadly superior selection method.

1. **Several quantitative statements exceed the evidence.**

   [main.tex:133](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:133) says *every* coverage-oriented selector gains 11–17 points. At k = 3, greedy coverage gains **9.18 points**; the **10.73-point** result comes from exact coverage, which is absent from Table 2. Pairwise diversity gains **19.21 points** at k = 8, also outside that range.

   [main.tex:106](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:106) attributes the 2,400× result to all 79 models failing together. It is the median amplification for sampled **eight-model subsets**.

   The claims file also says E5 intervals exclude zero throughout n_cal ≤ 250, k ≥ 3. They do not: at n_cal = 50, k = 3, KPES-2 minus pairwise diversity is **−2.3 [−5.8, +0.9] points**.

   **Minimum fix:** Name the exact contrasts behind the coverage headline; correct the eight-model subset description; and restrict the uniform E5 significance statement to **HELM, natural sampling, n_cal = 50/100/250, k = 5/8**.

2. **The suppression narrative generalizes across formats more than the results permit.**

   The draft says code suppression is mostly lost ties. Appendix Table 6 instead shows LRB-small code at k = 8 as **42% outvoted, 36% fragmented, 22% tie lost**. Flagship code is **100% tie lost**. Small-pool math is **60% outvoted**.

   Likewise, “recovers most of what plurality loses” overstates the small-pool result: the headline methods recover approximately **30% and 60%** of suppressed answers, respectively, before accounting for answers they break.

   **Minimum fix:** Describe the pool-specific pattern directly and replace “most” with “part.” Carry the **k ≥ 3** qualification into the abstract’s HELM statement. Frame the conclusion around observed correct responses remaining available, rather than implying that aggregation accounts for all knowledge loss.

3. **The methods section omits consequential qualifications.**

   The blanket shared-Poisson-bootstrap description does not describe E1’s intervals. E1 uses its separate bootstrap procedure, with IRT parameters held fixed. The claim that KPES-2 reaches the exhaustive optimum is established only for **k ≤ 3**, not k = 5 or 8.

   The paper also needs enough detail to identify the headline procedures: stacker features and regularization, competence shrinkage, pool membership, and dataset lists. Currently these largely remain in code.

   **Minimum fix:** Add a compact methods appendix with these settings and an explicit E1 protocol exception. Qualify exhaustive optimality and describe held-out-subject results as **similar observed coverage**, rather than established equivalence. No new experiment is needed.

4. **The compiled PDF has visible table overflows.**

   In :codex-file-citation{path="C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.pdf" purpose="source"}, Table 3 on page 4 intrudes into the neighboring text; Table 6 on page 7 exceeds its column; and Table 7 on page 8 reaches the page edge. The build log confirms substantial overfull boxes.

   **Minimum fix:** Shorten column labels, reduce column spacing, make Table 6 span both columns, and split Table 7 if necessary. Keep the main aggregation table before the references, then recompile and inspect those pages. The decomposition figure itself is readable and consistent with its source summaries.

## Round 4 — Score 8/10, verdict: ready (2026-11-28, same thread)

Stop condition met (score >= 8). Fixes before this round: 5f68c21. The three minor reporting edits requested here were applied afterwards (no further review).

### Raw reviewer response (verbatim)

Score: 8/10
Verdict: ready

The round-3 fixes are implemented. The numerical scopes, per-pool suppression account, methods appendix, exhaustive-search caveat, and E1 bootstrap exception now match the artifacts. In :codex-file-citation{path="C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.pdf" purpose="source"}, the table overlaps are resolved and the main aggregation table precedes the references.

This meets the requested ACL theme-track bar as an analysis paper. The coverage–accuracy tradeoff, conditional aggregation gains, and negative minimax results form a coherent contribution. Limited generality and absent worst-group improvements are acknowledged adequately. I find no remaining research-level blocker or need for additional experiments.

Remaining weaknesses, ranked—all minor reporting edits:

1. **“Pre-specified O2 contrast” misdescribes how the reported selector was chosen.**  
   [e02_e04_selection.py:108](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e02_e04_selection.py:108) chooses between greedy and exact coverage using test worst-group coverage. The hypothesis may have been specified beforehand, but that particular winner is data-dependent.

   **Minimum fix:** Replace “pre-specified contrast” with “reported coverage contrast,” disclose the winner selection, and describe its intervals as conditional on the reported selector. The underlying coverage finding remains useful.

2. **The introduction’s E1 percentages use different denominators.**  
   “Over-predicts by 18%” and “under-predicts by 19%” obscure the otherwise correct ratios. Relative to observed failure, the k = 8 discrepancies are approximately **22.3% overprediction** and **16.1% underprediction**.

   **Minimum fix:** Use the unambiguous ratios already reported in Table 1: **empirical/pairwise = 0.818; empirical/IRT = 1.191**. No recalculation is needed.

3. **A few documentation remnants remain.**  
   C4 in the claims file still broadly characterizes code and math suppression as ties or fragmentation, although the draft now correctly distinguishes pools. The setup’s “20–300 test questions” description applies approximately to HELM, not every LRB group. The limitations refer to exploratory best-combination tables “in the appendix,” but the appendix contains the named contrasts.

   **Minimum fix:** Synchronize C4 with the corrected draft, qualify the group-size sentence, and remove the stale appendix reference.

The five-dimension assessment remains Higher **7**, Faster **5**, Stronger **5**, Cheaper **5**, Broader **6**. The submission’s value comes from its measured analysis and clear limitations; it does not depend on claiming a universally better ensemble method.
## Loop summary

| round | score | verdict |
|---|---|---|
| 1 | 6.5 | almost |
| 2 | 7.5 | almost |
| 3 | 7.5 | almost |
| 4 | 8.0 | ready |


## Round 5 - Score 8/10, verdict: almost (2026-11-30, fresh thread)

After the presentation pass (six planned figures, humanized prose) and the CulturalBench replication (Section 8, Figure 6).
Reviewer: Codex CLI, `gpt-5.6-sol`, reasoning effort `medium`, read-only, a fresh thread given only `review-stage/ROUND5_REQUEST.md` (95k tokens).
A first attempt resumed the round 1-4 thread and hit the usage limit before answering (about 741k tokens of reloaded history); fresh threads are the cheaper default from now on.

### Raw reviewer response (verbatim)

Score: 8/10  
Verdict: almost

1. **Minor—Figure 5 has a replicate-count contradiction.** Its caption says 20 replicates, while Appendix Table 2 says 50; the plotted values match the table. Minimum fix: change “20 replicates” to “50 replicates.” :codex-file-citation{path="C:\Users\nigel\Desktop\ACL-27\kpes-knowledge-collapse\paper\main.pdf" purpose="source"}

2. **Minor—auditability.** The four Codex-model and six open-model accuracy ranges (.874–.923 and .447–.643) are not recorded in the named summaries, although the principal Section 8, abstract, and contribution numbers are supported. Minimum fix: add per-model accuracies to a tracked summary or omit the ranges. :codex-file-citation{path="C:\Users\nigel\Desktop\ACL-27\kpes-knowledge-collapse\experiments\e08_summary_culturalbench.json" purpose="source"}

Otherwise, the cultural claims are appropriately scoped, Figure 6 is consistent with its caption, the main text ends on page 7, and the submission appears anonymous. :codex-file-citation{path="C:\Users\nigel\Desktop\ACL-27\kpes-knowledge-collapse\paper\main.tex" purpose="source"}

### Fixes applied after this round
1. Figure 5 caption and script docstring: 20 -> 50 replicates (matches `e05_summary.json` and appendix Table 2).
2. Per-model CulturalBench accuracies now tracked in `experiments/e07_pool_culturalbench*.json` (written by `scripts/build_culturalbench_bench.py`; the rebuilt bench is byte-identical) and listed in the appendix.


## Round 6 - Score 7.5/10, verdict: almost (2026-12-03, fresh thread, requested by Nige: loop ARIS + HKUSTDial until 8 and ready)

After adding the preregistered BLEnD paragraph (5-model pool; reversal not replicated). Reviewer: Codex CLI, gpt-6.1-terra, effort medium, read-only, prompt = request + numbers file + preregistration decision tree + full main.tex (review-stage/ROUND6_REVIEW_terra_medium.md).
Findings: (1) family-check sentence contradicted the numbers file (family_pool = Phi, Qwen2.5-3B, SmolLM3, not the full pool) and the 8-to-5 pool change was unexplained; (2) the Discussion's headline was broader than the evidence and the preregistered reading; (3) the US/UK statistic mixed macro and pooled language; (4) the BLEnD bib entry was unverified and "cached outputs only" was misleading.
HKUSTDial dimensions: Higher 7, Faster 7, Stronger 7, Cheaper 6, Broader 6.
Fixes applied: pool-change sentence (four cached models plus cached SmolLM3-3B, fixed before test scoring); family and matched checks described as degenerate by construction; US/UK numbers labelled macro-country with the benchmark's construction; Discussion opening rewritten (suppression as a component of plurality error; trade-off confined to HELM); "Apart from CulturalBench and BLEnD"; bib entry verified against arXiv 2406.09948 (22 authors, NeurIPS 2024 D&B; title and first authors match).

## Round 7 - Score 8/10, verdict: ready (2026-12-03, fresh thread)

Reviewer: Codex CLI, gpt-6.1-terra, effort medium, read-only, full main.tex in the prompt (review-stage/ROUND7_REVIEW_terra_medium.md). **Stop condition met (ARIS >= 8 and ready).** HKUSTDial dimensions: Higher 7, Faster 5, Stronger 8, Cheaper 6, Broader 8.
Three minor edits applied afterwards, no further review: limitations now say only the matched-capability and one-model-per-family robustness checks are degenerate; the US/UK count is the pooled 555 while 24.4% and 18.4% are country-level averages; the capability-imbalance sentence is hedged and notes the protocol confound.

| round | score | verdict |
|---|---|---|
| 5 | 8.0 | almost |
| 6 | 7.5 | almost |
| 7 | 8.0 | ready |
