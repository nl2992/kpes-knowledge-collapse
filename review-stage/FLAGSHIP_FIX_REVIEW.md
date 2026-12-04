**Verdict: sound with fixes.** SimpleQA exclusion is justified, and the central decomposition survives. The cost claim at exactly 1× gpt-5’s cost is currently wrong.

The upstream [SimpleQA evaluator](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/external/LLMRouterBench/evaluation/SimpleQA/simpleqa.py:72) explicitly returns the grader result as `prediction`. In gpt-5’s 4,326 records, every `A` corresponds to score 1 and every `B/C` to score 0. Voting over these letters uses correctness information rather than model answers. Exclusion is a defensible minimal fix. Using `raw_output` could support a separate analysis, but requires a specified answer-comparison protocol; switching fields alone would vote over verbose response strings.

The current cache contains **6,992 × 12** observations. The rewritten principal results agree with the JSON: **39.1%** suppression share, **18.4%** conditional suppression, plurality **.6337** versus best single **.6652**, and coverage plus subject competence approximately matching that single model. Figures 3–4 previews and flagship appendix table entries reflect the corrected pool. CulturalBench capability analyses are unaffected; retaining SimpleQA in format/discipline lookup dictionaries does not reintroduce excluded rows.

Ranked findings:

1. **High — Budget rounding reverses the result at nominal 1× cost.**  
   [e09_cost_paired.py:35](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e09_cost_paired.py:35) rounds gpt-5’s cost from **0.0426014846** to **0.04260**, then excludes gpt-5 using `cost <= budget`. Consequently, the reported +1.0-point comparison uses DeepSeek-R1 as the single-model reference. No additional ensemble becomes eligible at the precise budget. With gpt-5 eligible, the recorded ensemble accuracy **.5954** versus **.6652** implies **−6.98 points**, not +0.96.  
   **Minimal fix:** retain full precision for eligibility, round only for display, rerun paired intervals, and revise the abstract, contribution 7, cost paragraph and README. The +0.1-point result concerns tested budgets starting at **1.1×**, not exactly 1×.

2. **High — Active documentation still reports the invalid flagship gains.**  
   [README.md:19](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/README.md:19) retains “30–60%” recovery and “4–6 points” above the best single. [notes/e08_results.md:28](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/notes/e08_results.md:28) retains old accuracies and a +6.0-point flagship gain. [PAPER_CLAIMS.md:19](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/review-stage/PAPER_CLAIMS.md:19) still claims majority suppression across all three pools.  
   **Minimal fix:** update these active summaries or explicitly mark their affected sections as superseded.

3. **Medium — A second cost analysis still includes excluded datasets in prices.**  
   [e03_e06_e09_e10.py:91](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e03_e06_e09_e10.py:91) computes costs from every available dataset while evaluating accuracy on the corrected flagship pool. Its saved gpt-5 cost is **.04063**, versus **.04260** in the corrected paired analysis.  
   **Minimal fix:** restrict this descriptive Pareto analysis to the same retained datasets and question weights.

4. **Medium — The rerun script does not invalidate the old cache.**  
   [protocol.py:46](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/src/kpes/protocol.py:46) returns an existing cache before applying exclusions. The rerun script neither archives nor rebuilds it. The current cache is corrected, but rerunning from the previous repository state can silently preserve SimpleQA.  
   **Minimal fix:** explicitly archive/rebuild the flagship cache before rerunning; make the script stop on errors.

5. **Medium — Recovery percentages are attributed too narrowly.**  
   [main.tex:208](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:208) attributes 38%/41% recovery to competence weighting and stacking. The small-pool **38%** comes from **group routing**; flagship **40.99%** comes from dependence-adjusted weighting, although discipline competence also rounds to 41%.  
   **Minimal fix:** name the corresponding methods and selectors, or say “evaluated non-plurality aggregators.”

6. **Medium — The flagship selection bound is stale or underspecified.**  
   [main.tex:168](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:168) says voted accuracy stays within ±0.4 points. Pairwise diversity reaches **−1.20 points** at \(k=8\); the MI-inspired selector reaches **−1.60 points** at \(k=5\).  
   **Minimal fix:** explicitly restrict the statement to exact/greedy coverage selection, or update the range.

7. **Low — Tighten wording and one residual number.**  
   “Suppression dominates” needs qualification because flagship suppression is **39%** of error. “Only matches” should mean “shows no detectable improvement,” unless equivalence is tested. Worst-dataset losses at 0.5× and nominal 1× have intervals crossing zero. Finally, [main.tex:202](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:202) should report **95%**, not 96%, of flagship code questions with all answers distinct: the JSON value is **94.69%**.

No files were changed. This was source/data inspection and read-only arithmetic verification; full Python reruns were unavailable because launching the environment’s Python executable was denied.