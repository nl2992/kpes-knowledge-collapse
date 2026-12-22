Score: 8/10  
Verdict: almost

**I would submit after two small factual corrections, rather than submit the literal current text. No further experiment is needed.** The empirical contribution is credible for an ACL long paper, and E82 substantially strengthens its explanation of why coverage selection loses accuracy.

I reviewed the requested sources and stored JSON without editing files, running models, or executing experiment scripts. The checkout is now `90c0a3e`; its changes after `e65ca8b` concern the recovery/destruction figure and housekeeping. The audited claims are unchanged. This is a direct artifact review with provisional same-family assurance.

The remaining weaknesses, ranked:

1. **E90’s freshness qualification has not propagated throughout the manuscript. Blocks the current freshness wording.**

   [Appendix K](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:465) correctly discloses that MMLU-Pro appeared in both earlier LRB pools and that item-level separation was not checked. However, the abstract and Discussion still say **“fresh MMLU-Pro items,”** and the appendix heading says **“Fresh-benchmark check.”**

   P excludes MMLU-derived provenance; that does not establish separation from earlier LRB MMLU-Pro questions. The exact P overlap remains unestablished.

   **Minimum fix:** Replace these descriptions with **“a newly evaluated nine-model pool on MMLU-Pro.”** Rename the appendix paragraph accordingly. Update the claims register and results summary, while preserving the frozen protocol as the historical record.

   The expansion-only interpretation is now correct: all 300 P scenarios choose expansion, and the text explicitly states that the result provides no benefit over always expanding.

2. **E91b validates candidate-restricted pooling, but the manuscript overattributes the unrestricted gain to retention. Blocks that interpretation only.**

   The [E91b accounting](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e91b_restricted_pooling.json) is internally consistent:

   | Percentage points of test questions | P | S |
   |---|---:|---:|
   | Unrestricted recovery | 4.006 | 4.645 |
   | Destruction | 3.831 | 4.049 |
   | Correct rescue without a correct member answer | 0.213 | 0.191 |
   | Net unrestricted gain | **0.389** | **0.788** |
   | Net candidate-restricted gain | **0.388** | **0.766** |

   Thus, for P,
   \[
   0.389=4.006-3.831+0.213.
   \]
   Rescue contributes about **55% of the unrestricted net gain** on P and **24% on S**. Similar restricted and unrestricted accuracy does not establish identical recovered questions.

   Moreover, the reported approximately 0.2% measures **correct rescues**, not every output absent from the selected members’ answers.

   **Minimum replacement for the affected sentence:**

   > Candidate-restricted pooling retains gains of +0.39 and +0.77 points, demonstrating that an improvement is achievable through member-answer retention alone. Unrestricted pooling additionally makes correct rescues on 0.21% and 0.19% of questions.

   This closes the framework mismatch without weakening the useful E91b result.

3. **A few phrases still turn small or inconclusive differences into equality. Does not independently block submission.**

   The anti-defensive rewrite preserves the main limitations, but some local formulations are too categorical:

   - “Aggregation matches the best single model” on CulturalBench should retain **“shows no detectable gain over.”**
   - “A log pool matches plurality” should say **“shows no detectable difference on P and S separately.”**
   - E92 “adds no accuracy gain” overlooks HELM’s **+0.089 points [0.045, 0.142]** under its conditional scenario bootstrap. Say **“adds at most 0.09 points and mostly reproduces top-\(k\).”**

   These are precision edits, not reasons to undertake another research cycle.

4. **Semantic validation and transfer remain bounded. Does not block the present audit framing.**

   E88 has one grouping annotator and no agreement estimate; its +2.5-point interval includes zero. E87 tests one judge and grouping procedure. E84 does not establish a transferable mechanistic predictor, and E90 does not establish adaptive remedy selection. The manuscript largely acknowledges these boundaries appropriately.

The round-8 closure check is:

| Round-8 item | Round-9 assessment |
|---|---|
| E90 unused-benchmark/freshness claim | **Partially closed:** appendix disclosure is correct; abstract, Discussion and headings retain stronger wording. |
| E90 expansion-only interpretation | **Closed.** Always-expand identity and untested aggregation branch are explicit. |
| E91 retention versus rescue | **Experiment completed correctly; interpretation needs the correction above.** |
| Single-model comparator | **Closed:** correctly identified as the calibration-best member of each initial pool. |
| Interval and cost-proxy qualifications | **Substantially closed:** scenario variation and evaluation-count proxy are explicit. Repeat their applicability to E91–E92 for clarity. |
| E90 H2 values and tolerance | **Closed:** −0.24/−0.17 points and the 0.5-point tolerance are correctly reported. |
| Log-pool pooled versus separate-set result | **Closed in scope:** separate-set nulls and pooled positive result are distinguished in the results report. |
| Abstract capability-feature null; random gate; equivalence bound | **Closed:** bounded null wording, “no detectable advantage,” and “could account for” are present. |

The requested evaluator audit found:

| Component | Finding |
|---|---|
| **E82 cohorts** | Correct four-way partition, calibration-only selection/ranking, and consistent \(\Delta A=\Delta C-\Delta L\). The body’s HELM accuracy changes **−0.897, −2.029, −3.361 points**, coverage gains **+1.047, +1.801, +2.022**, supporter counts and newly covered accuracies match JSON. |
| **E82 auxiliary fields** | [`retention_old`](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e82_coverage_transition.py:58) incorrectly returns 1 for uncovered cohorts, where retention is undefined. The `m == w` diagnostic pools distinct correct strings and is unsuitable as a general free-form tie measure. Neither affects the HELM paragraph. The documented correct-labelled empty LRB answers also require selectable-answer coverage when interpreting voting loss. |
| **E83 enumeration and redraw** | Exact enumeration correctly preserves member rank and calibration-rank tie resolution. The multiple-correct-letter exclusion is implemented. Empirical redraw uses held-out correctness, selected-member observations and 0.5 smoothing, so its interpretation must remain diagnostic. The manuscript now does that. Screening applies to the sampled initial pool. |
| **E84 leakage** | No direct within-split feature/outcome leakage found: features and plug-in retention use A; outcomes use B. LRB cross-pool question exposure remains and is disclosed. The plug-in baseline is correctly described as a fitted predictor. |
| **E85 threshold and ordering** | Fixed-zero decisions are primary; fitted-threshold results remain descriptive. Randomized presentation order is correctly separated from stored `(a0,a1)` logits, and analysis uses `a1−a0`. No reversal defect found. |
| **E85 auxiliary uncertainty** | The `ci_item` bootstrap resamples only challenger-pair items while dividing by 8,900. It conditions on pair availability rather than implementing an ordinary all-item bootstrap. Include zero-contribution non-pair items or label that interval conditional. The manuscript uses the correctly denominator-adjusted language bootstrap, so its reported intervals are unaffected. |
| **E86 scope** | Certifies the listed four benchmarks’ `grouped_split` partitions, not E68/E84’s 50/50 partitions or every later experiment. `statistics_audit_v4.md` still overextends its description to “E85 to E92”; narrow that record. |
| **E87 grouping** | Group construction is correctness-blind; transitive closure and fixed representative scoring are implemented as described. Strict grouping has the same accuracy as normalization but different clusters. The current manuscript correctly presents an unsuccessful pilot rather than a general semantic-judging conclusion. |
| **E91b** | Calibration-only temperature fitting and candidate restriction are implemented correctly. Recovery, destruction and rescue reconcile with accuracy differences. The remaining problem is prose attribution. |

Appendix K’s principal E83–E89 numbers also agree with stored results: E83’s observed/uniform rates, E84’s MAEs, E85’s fixed-threshold contrasts, E87’s accuracies, E88’s interval and E89’s accuracy/cost figures.

Comparing the post-round-8-fix manuscript (`7eb1f2e`) with `e65ca8b`, I found **no changes to experimental estimates, sample sizes or interval endpoints** from the anti-defensive pass. The dependence warning, stronger-anchor nulls, retrospective status, annotation limitations, unmatched judge/member cost and post-E90 remedy selection remain disclosed. The categorical equality phrases above are the main regressions in precision.

For Part 2, **the single most valuable manuscript change is to put a compact availability–retention synthesis beside E82 in the body.** Connect three findings:

- Coverage selection weakens consensus on already-covered questions.
- Accuracy floors mostly return to top-\(k\), avoiding the loss with little additional gain.
- Candidate-restricted probability pooling gives a modest retention improvement, while stage shares have not reliably improved remedy choice.

Cut the standalone cascade section and retain its details in the existing appendix to make room. This would make the contribution easier to recognize than another appendix experiment. **Keep the current title:** it is memorable and fits the corrected answer-level framing; another retitle is optional.

Only these further studies look worth considering. None is a submission prerequisite, and none repeats the completed E68–E87 analyses:

| Priority | Question | Data needs | Estimated cost |
|---|---|---|---|
| **P1** | Are E88’s semantic groups reproducible, and does residual suppression survive adjudication? | **Human:** a second independent grouping of the cached 200 items, followed by adjudication. | Approximately **15–30 annotation hours**, plus adjudication. |
| **P2** | Does frozen restricted pooling transfer, and does diagnosis help where both action branches operate? | Genuinely untouched, deduplicated questions and a new pool; **local inference or API**. Compare frozen policies with fixed actions and measure actual cost. | Tens of thousands of member passes; roughly **several laptop-GPU days**, depending on models. |
| **P2, inexpensive** | How much do E90–E92 intervals change under shared-question uncertainty? | **Cached** logits; shared-question resampling across seeds and \(k\), with fitted-policy conditioning stated explicitly. | Approximately **half to one analyst day**, plus CPU analysis. |

**My submission decision is unchanged by the remaining experimental uncertainties: correct the freshness and E91 attribution sentences, then submit.**
