Score: 8/10  
Verdict: almost

E74–E77 make the paper more defensible. The E69 tie-break defect is corrected, E76 repairs the first-stage nesting problem, and the negative intervention results now support a coherent analysis contribution. They do not establish an effective diagnosis-guided method or a general information bottleneck.

I reviewed HEAD `cf71bff`, all requested files, the stored E74–E77 outputs, and relevant evaluator dependencies. No models or experiment scripts were run, and no files were edited. This is a direct artifact review, with same-family independence and provisional assessment; PDF layout and external bibliography accuracy were not revalidated.

**Part 1. Remaining weaknesses, ranked**

1. **The proposed story is coherent, but the abstract and early framework have not fully adopted it. Submission blocker: yes for the contradictory wording; the fix is textual.**

   The Discussion now states the right conclusion: diagnosis locates the loss but did not improve remedy selection beyond capability features. However, the Introduction says the three stages “call for different remedies,” and the framework says each “points at a different remedy.” Those statements suggest the actionability that E74 failed to demonstrate. See [main.tex:54](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:54), [main.tex:77](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:77), and [main.tex:247](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:247).

   **Minimum fix:** Describe stages as locating observed losses and identifying *possible intervention classes*. State that choosing a beneficial intervention requires additional evidence. Add this result to the abstract and one contribution bullet.

   Also state the accounting’s assumption explicitly: the aggregator selects among selected members’ answers. “Every ensemble error” is otherwise too broad for generative aggregators.

2. **The new uncertainty estimates still do not support population-level or deployment conclusions. Submission blocker: conditional on retaining those interpretations.**

   E74 clusters by benchmark, \(k\), and seed, but questions overlap across these clusters. The 900 scenarios are repeated pool draws and splits of four cached benchmarks, not 900 independent environments. E76 resamples individual competing items, ignoring language/topic dependence and conditioning on the observed disagreement population. Appendix K acknowledges dependence, which is good, but disclosure does not repair an interval.

   The later-seed policy evaluation is especially limited: its training targets and evaluation targets reuse the same underlying question collection. The LRB leave-one-benchmark-out comparisons also involve overlapping questions across the two pools.

   **Minimum fix:** Call these cached-scenario evaluations, identify their dependence explicitly, and avoid established non-inferiority, independent replication, or general transfer language. Either reconstruct uncertainty using shared question/cluster weights or retain descriptive estimates without strong inferential claims.

   The main paper’s earlier shared-question bootstrap is a useful precedent. See [e74_analysis.py:17](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e74_analysis.py:17) and [e76_nested_ladder.py:48](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e76_nested_ladder.py:48).

3. **Several null results are still described as absence of information. Submission blocker: yes for the strongest wording; no new experiment is required to fix it.**

   Failure of specified logistic and boosted estimators establishes no detected predictive benefit under those procedures. It does not establish that the features contain no useful information.

   Two passages need particular attention:

   - Appendix K says capability-plus-diagnosis policies “have no lower regret” in all settings. CulturalBench actually has a small favorable point estimate, with uncertainty including zero.
   - The body still promotes E72’s \(+0.10\)-point result, although its feature generation was incompletely nested. E76 should be the primary feature-ladder evidence.

   **Minimum fix:** Use “no reliable incremental predictive gain under the evaluated estimators.” Replace the body’s E72 comparison with the E76 result, while retaining E72 as exploratory history in the appendix. Reconcile the stronger statements in [e72_results.md:14](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/upgrade_v4/e72_results.md:14) and the claims register.

4. **E74’s comparator and cost labels are broader than their implementations. Submission blocker: conditional on using them to claim superiority or efficiency.**

   “Strongest single” means the calibration-best model **inside the initial half-pool**. Expansion can access the full pool. Thus the reported \(+1.74\) points does not establish an advantage over the strongest available full-pool single model.

   The 49% saving is a counterfactual count of required calibration responses under the specified acquisition policy. It is not measured generation cost, label cost, monetary cost, or end-to-end calibration cost. In an already cached setting, those response-generation costs are sunk.

   The CPU comparison is also incomplete: the diagnosis timer excludes accuracy computation and does not include fitting its chosen weighted aggregator.

   **Minimum fix:** Rename the comparator “best initial-pool single model.” Describe the saving as “49% fewer required calibration member responses under this acquisition model.” Keep the benchmark-default explanation prominent. Do not promote the CPU timings as a complete policy-cost comparison. See [e74_action_table.py:23](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e74_action_table.py:23), [e74_action_table.py:44](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e74_action_table.py:44), and [e74_analysis.py:44](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e74_analysis.py:44).

5. **E75 is useful evidence, but “500 labels suffice” needs a more conditional presentation. Submission blocker: no after qualification.**

   The reported median rate errors match the artifact. However:

   - These are medians against a finite held-out reference, not confidence bounds on population estimation error.
   - Selection, ranking, and diagnosis are recomputed on the same calibration subsample.
   - The 88–100% identification result conditions on an **observed held-out stage gap** of at least 3 points.
   - HELM \(k=3\) has no eligible cases.
   - LRB-small \(k=3\) has only **31 eligible draws out of 500**; its unconditional dominant-stage accuracy is 67.4%.
   - Frontier dominance is trivial to predict here because pool absence wins throughout.

   **Minimum fix:** Report eligible counts, unconditional accuracy, and a benchmark-default baseline. Say “500 labeled questions gave low median stage-rate discrepancies in these cached pools; dominant-stage identification was high among empirically well-separated cases.” Each question requires outputs from the relevant pool members.

6. **Meaning-level free-form validity remains the largest substantive gap. Submission blocker: no under the current bounded framing; important for 8.5–9.**

   E70A is now correctly described as lexical clustering and a gold-assisted bound. Neither the human grouping nor the automatic grouping validates semantic equivalence. The human correctness labels remain valuable, but their disagreement and uncertainty prevent a broad semantic conclusion.

   **Minimum fix:** Keep free-form evidence explicitly bounded and post hoc. Independent equivalence annotation or E70B would provide considerably more acceptance value than another tuned intervention rule.

7. **The strongest controls are buried, while the cascade still occupies disproportionate body space. Submission blocker: no.**

   Matching questions and pool size removes the headline small-versus-frontier dominant-stage contrast. Stronger conventional predictors remove the apparent regime-model advantage. These are central qualifications, not peripheral appendix details.

   **Minimum fix:** Promote a compact matched-pool table and the diagnosis-versus-action result into the body. Compress the cascade into a short application paragraph, with details in the appendix.

8. **E73 and the supporting records need reconciliation before further confirmation work. Submission blocker: no for this analysis paper; yes before executing E73 as a confirmatory method study.**

   E73 still restricts attention to pools below the 0.50 absence threshold, where its rule always chooses weighting. Its 7,000-item calculation assumes zero true deficit, although the pooled E74 deficit is approximately −0.52 points against a −0.50-point margin. Increasing sample size does not make a truly inferior policy non-inferior.

   The tracker also retains outdated actionability-oriented restructuring instructions and an earlier favorable non-inferiority interpretation.

   **Minimum fix:** Preserve the original frozen plan, add a separate amendment before new data collection, and choose its endpoint using the corrected evidence. Finish the existing bibliography, compute, and submission-checklist TODOs.

**Script audit**

| Component | Assessment |
|---|---|
| **E74 action table** | Calibration-derived rankings now govern test plurality and representative scoring. Weighted aggregation fits on calibration. I found no remaining within-scenario test-label ranking pathway. Calibration utilities are resubstitution scores; that is a valid simple policy definition, but not an independent validation estimate. |
| **E74 capability features** | Features are calibration-derived. However, `base_cal_acc` was added beyond the protocol’s enumerated capability set. This is legitimate information, but a protocol deviation that matters to incremental-value interpretation. Report it and distinguish the prespecified feature set. |
| **E74 shuffled control** | Entire diagnosis vectors are shuffled together, preserving their sum. However, shuffling occurs within benchmark **before** the later-seed train/test separation, so held-out-seed calibration statistics can enter training rows. No test utilities are shuffled into features, but this is not a clean inductive negative control. Shuffle separately within partitions and appropriate benchmark/\(k\) strata. |
| **E74 policy holdouts** | Benchmark holdouts are stronger than later-seed holdouts. The latter reuse underlying questions; the two LRB pools also share questions. These establish limited scenario/pool transfer, not untouched-question confirmation. |
| **E75** | Test rankings use calibration information. No direct test-label feature leakage found. The principal issues are post-selection estimation, finite-reference conditioning, weak effective sample size, and missing default baselines. The implementation uses 10 draws rather than the protocol’s 20; the results disclose this, but it should be recorded as a deviation. |
| **E76** | The previous first-stage nesting defect is repaired: inner features are regenerated inside each outer training partition. Gate thresholds use gate-training predictions, which can overfit but do not leak outer-test labels. This qualifies the negative result; it does not invalidate the outer evaluation. |
| **E76 baseline and uncertainty** | The 1.37-point “stacker” comparator is the thresholded `dp` rule, not the raw 1.49-point R3p result. Name it accordingly. Point-estimate denominators include all items correctly; the bootstrap conditions on competing items and omits language clustering. |
| **E77** | Features and voting ranks come from the feature half; retention comes from the outcome half. No direct outcome-feature leakage found. The “strongest baseline” is the minimum test MAE across several baselines: a descriptive comparison envelope, not a deployable baseline selected without test outcomes. It makes the negative comparison conservative. |

**Appendix K overstatement audit**

The principal numerical summaries agree with the stored outputs. The remaining changes are interpretive:

- Replace “no detectable information” with “no detectable incremental predictive benefit under these estimators.”
- Replace “no lower regret … in four … settings” with “no reliable improvement”; CulturalBench’s point estimate is favorable.
- Replace “relationships replicate” with “associations were positive in four of six evaluated cells,” given shared data and nominal intervals.
- Qualify the 500-label result as described above.
- Describe response-count savings as a modeled acquisition requirement.
- Clarify that “joint” means coverage selection plus weighted aggregation.
- Keep E77’s failed stronger-baseline comparison adjacent to the older accuracy-only success.

**What the abstract and body should claim**

The story is now coherent **as an empirical audit**:

> For answer-selecting ensembles, the decomposition locates observed losses at pool availability, member selection, and aggregation. Coverage gains need not become accuracy gains. In the evaluated cached scenarios, stage shares did not provide reliable incremental action-selection benefit beyond conventional ensemble statistics.

A suitable abstract addition would be:

> “The decomposition locates observed losses but did not improve intervention choice beyond capability features in 900 cached scenarios.”

The abstract should also qualify its cross-pool comparison:

> “These rates depend on the evaluated pool and question mix; matching LLMRouterBench questions and pool size makes pool absence dominant in both pools.”

Retain the strong descriptive measurements, the MMLU coverage reversal, challenger-specific headroom, and gross-versus-net recovery distinction. Avoid claims of a universal identification barrier, causal capability imbalance, validated semantic suppression, or an effective diagnosis-guided intervention method.

**Part 2. What would move this toward 8.5–9**

An 8.5 paper is achievable through tighter claims, valid uncertainty, better body organization, and one convincing semantic or mechanistic extension. A 9 needs a more distinctive finding that survives independent evaluation. Another weak positive against the status quo is unlikely to provide that.

My preferred sequence is:

1. Resolve the reporting and evaluator qualifications above.
2. Reconstruct dependence-aware uncertainty and clean holdout controls.
3. Obtain independent semantic equivalence labels, preferably with fresh free-form questions.
4. Run either a wrong-answer-collision mechanism test or a question-aware identification experiment with a strong direct-answer control.
5. Reserve untouched data for one frozen confirmation of the resulting claim.

The following is an exhaustive list of worthwhile remaining tests I can identify from these artifacts. It excludes the already completed E74 tournament, ordinary feature ablation, stage-action correlations, response-count frontier, E75 subsampling, E76 ladder, and E77 baseline/denominator comparisons. The first four are **unrun validation extensions**, not requests to repeat those experiments unchanged.

For every proposed study, freeze both criteria before examining its results. **S** denotes the stronger criterion; **L** is a separately declared, narrower outcome. Neither permits relaxing validity requirements after scoring. Score effects are approximate, conditional, and non-additive. Costs are analysis time or response/judgment counts, not current provider prices.

1. **Dependence-aware uncertainty reconstruction — P0 for inferential claims.**  
   **Question/data/models:** Which E68–E77 conclusions survive shared-question weights across seeds, sizes, and pool draws, plus language/template clustering where appropriate? Use existing member outputs and item-level decisions. **Needs:** Cached outputs only. **Freeze:** S: every retained inferential claim survives uncertainty matched to its estimand; L: retain point estimates descriptively where intervals become inconclusive. **Claims:** Survival strengthens the measured associations; failure requires withdrawing significance, not the observed accounting. **Score effect:** Protects 8; potentially +0.1–0.2. **Cost:** 12–24 analysis hours.

2. **Question-disjoint policy evaluation and partition-local controls — P0 for transfer claims.**  
   **Question/data/models:** Does incremental diagnosis value survive truly separate meta-training and evaluation questions, including removal of shared LRB items? Use E74’s four pools and fixed boosted policies. Compare prespecified C, augmented C, C+D, benchmark-only, and split-local shuffled D. **Needs:** Cached outputs; statistical fitting only. **Freeze:** S: ≥10% regret reduction in two disjoint settings with positive paired uncertainty; L: positive evidence in one setting without pooled harm. **Claims:** Positive supports incremental action value; partial supports setting-specific value; null limits the tested policy family. **Score:** +0.1–0.3. **Cost:** 16–32 hours.

3. **Matched-access action tournament — P1; P0 for strongest-single superiority.**  
   **Question/data/models:** Does diagnosis help when policies may also choose no intervention, the best initial-pool single model, and the best full-pool single model under explicit acquisition budgets? Use cached E74 pools; independently validate action choice within calibration. **Needs:** Cached outputs only. **Freeze:** S: ≥0.5 pp over the strongest matched-access policy with positive uncertainty; L: within 0.5 pp at ≥20% lower acquisition requirement. **Claims:** Success supports useful allocation; L supports a scoped trade-off; failure attributes earlier gains to comparator/access restrictions. **Score:** +0.1–0.3. **Cost:** 12–24 hours.

4. **Separated selection, diagnosis, and reference samples — P1.**  
   **Question/data/models:** Does E75’s reliability survive selecting the ensemble on one partition, estimating stages on another, and evaluating against a third? Use the four cached pools, sizes 50–1,000, and benchmark-default dominant-stage predictors. **Needs:** Cached outputs only. **Freeze:** S: at 500 diagnostic questions, median error ≤2 pp and ≥80% dominant-stage accuracy for reference gaps ≥3 pp in three benchmarks, with meaningful improvement over defaults; L: ≤4 pp and ≥70%, explicitly conditional. **Claims:** Success supports calibration reliability beyond defaults; partial supports restricted use; failure makes the current reliability result design-specific. **Score:** +0.1–0.2. **Cost:** 8–16 hours.

5. **Common-support capability/composition contrast — P1.**  
   **Question/data/models:** Does imbalance retain an association after matching mean and maximum accuracy, dependence, family composition, and \(k\)? Use E68 ensembles, deduplicated and restricted to common support. **Needs:** Cached outputs only. **Freeze:** S: a prespecified ≥2 pp retention contrast in three settings; L: consistent ≥1 pp contrast in two. **Claims:** Positive supports a conditional observational association; sign reversal changes the mechanism interpretation; null removes imbalance as an explanatory finding. **Score:** +0.1–0.3. **Cost:** 12–24 hours.

6. **Wrong-answer collision counterfactual — P1.**  
   **Question/data/models:** How much suppression results from shared wrong-option identities beyond correlated correctness? Use cached HELM, CulturalBench, and LRB multiple-choice answers; preserve correctness while randomizing wrong identities under frozen constraints. **Needs:** Cached outputs only. **Freeze:** S: suppression decreases ≥2 pp in three settings; L: ≥1 pp in two. **Claims:** Success identifies wrong-answer concentration as a synthetic mechanism; partial narrows its scope; null points toward capability, ties, or other structure. This remains a counterfactual diagnostic. **Score:** +0.1–0.3. **Cost:** 4–8 hours.

7. **Targeted expansion versus acquiring strength — P1.**  
   **Question/data/models:** Does calibration-selected specialist or low-dependence expansion outperform buying a stronger single model? Use costed LRB pools and shared questions, with budgets fixed beforehand. **Needs:** Cached outputs only. **Freeze:** S: ≥1 pp over the best affordable single model and ≥20% lower pool absence; L: ≥0.5 pp with positive uncertainty in one budget regime. **Claims:** Success supports complementary acquisition; partial supports a budget-specific opportunity; null favors capability acquisition or no expansion. **Score:** +0.1–0.2. **Cost:** 6–12 hours.

8. **Selection optimized for retained correctness — P1.**  
   **Question/data/models:** Can a cross-fitted retained-accuracy objective preserve coverage gains without the voting penalty? Compare top-\(k\), coverage, plurality-greedy, and one frozen retention objective on existing pools, using the same aggregator. **Needs:** Cached outputs only. **Freeze:** S: ≥1 pp over top-\(k\) and coverage in two held-out settings; L: retain ≥3 pp coverage improvement while staying within 0.5 pp of top-\(k\). **Claims:** Success supports retention-aware selection; L supports a trade-off improvement; null strengthens the limits of coverage optimization. **Score:** +0.1–0.3. **Cost:** 16–32 hours.

9. **Learn override utility on all disagreement outcomes — P1.**  
   **Question/data/models:** Does modeling recovery, destruction, and neutral outcomes outperform single-correct training? Use all 6,546 E31 competing pairs, including 2,219 neither-correct cases, under repaired nesting. **Needs:** Cached logits only. **Freeze:** S: ≥0.5 pp over the single-correct gate at matched override rate, with positive uncertainty; L: positive gain at one frozen operating point without increased destruction. **Claims:** Success identifies an objective mismatch; partial supports one operating point; null narrows the useful training alternatives. **Score:** +0.1–0.2. **Cost:** 6–12 hours.

10. **Candidate-generation versus gate headroom — P1.**  
    **Question/data/models:** How much loss occurs because the chosen challenger excludes another correct selected-member answer? Compare chosen-challenger and all-member oracles on existing INCLUDE logits. **Needs:** Cached outputs only. **Freeze:** S: uncertainty distinguishes candidate-selection loss ≤10% from ≥25% of available recovery opportunities; L: report useful bounds without selecting either interpretation. **Claims:** Large loss implicates challenger construction; small loss strengthens the gate-identification interpretation; uncertainty leaves both open. **Score:** +0.1–0.2. **Cost:** 3–6 hours.

11. **Independently calibrated recovery–destruction curves — P1.**  
    **Question/data/models:** Do useful operating points survive threshold calibration separate from gate fitting? Use INCLUDE logits, nested gates, probability averaging, and fixed override budgets. **Needs:** Cached outputs only. **Freeze:** S: ≥1 pp gain with positive uncertainty under a declared destruction budget; L: ≥0.5 pp with positive uncertainty. Report subgroup uncertainty separately. **Claims:** Success supports a usable operating region; partial supports a smaller gain; null shows that ranking discrimination has not produced operational benefit. **Score:** +0.1–0.2. **Cost:** 8–16 hours.

12. **Question-aware identification with a direct-answer control — P1; highest-value identification extension.**  
    **Question/data/models:** Does reading the question help identify minority answers beyond stronger-model capability? Use a frozen three-member pool and one judge on 2,000 calibration and approximately 13,000 fresh MCQs, subject to endpoint-specific power. Arms: question-only direct answering, candidates-only selection, question-plus-candidates selection. **Needs:** New local inference or API calls. **Freeze:** S: ≥1 pp over the strongest member-output baseline and a positive advantage over cost-matched direct answering; L: ≥0.5 pp over the baseline but parity with direct answering. **Claims:** S supports candidate information; L supports stronger-model assistance; null leaves identification unresolved. **Score:** +0.2–0.5. **Cost:** Roughly 45,000 judge passes.

13. **External-evidence identification — P1, conditional on 12.**  
    **Question/data/models:** Can evidence resolve disagreements beyond question-aware judging? Use 1,000 calibration and 3,000 fresh factual questions, the same member pool and judge, and identical retrieved evidence for selection and direct answering. **Needs:** Local inference/API calls and human evidence audits. **Freeze:** S: ≥1 pp over both question-only selection and evidence-equipped direct answering; L: improvement over question-only selection alone. **Claims:** S supports exploitable ensemble candidate value; L attributes gains to evidence access; null identifies limits of this evidence procedure. **Score:** +0.1–0.3. **Cost:** 12,000–20,000 calls and 200–400 evidence audits.

14. **Identification transfer across member populations — P1.**  
    **Question/data/models:** Does a fixed gate transfer beyond the original Qwen/Phi/SmolLM ensemble? Use cached logits where available, adding Llama, Gemma, and another family; hold out families and ensemble sizes separately. E37’s existing unseen-family result remains part of the baseline evidence. **Needs:** Cached outputs plus local inference for missing combinations. **Freeze:** S: ≥1 pp over the strongest simple baseline in two unseen-member settings; L: non-inferiority within 0.5 pp across settings and a positive gain in one. **Claims:** Success supports transfer; partial supports recalibration-limited use; null restricts the method to its development population. **Score:** +0.1–0.3. **Cost:** 12–24 hours plus 10,000–30,000 member passes.

15. **Independent semantic reannotation of E70A — P1; P0 for semantic claims.**  
    **Question/data/models:** Does suppression survive genuine answer-equivalence grouping? Reannotate the existing 200 questions and 863 distinct answers with two fresh qualified annotators and independent adjudication; separate correctness from equivalence. **Needs:** Human annotation and cached analysis. **Freeze:** S: grouping precision ≥95%, declared agreement criteria, and residual suppression >10% of errors under both uncertainty treatments; L: reliable grouping and positive residual suppression on a restricted subset. **Claims:** Success supports semantic suppression; partial supports a bounded subset; failure identifies lexical fragmentation or unresolved annotation validity. **Score:** +0.1–0.3. **Cost:** Approximately 30–60 annotation hours.

16. **Fresh multilingual free-form replication, E70B — P1; strongest validity upgrade.**  
    **Question/data/models:** Does semantic suppression replicate on untouched questions? Collect 1,000 short-answer questions across ten frozen language/region strata with validated references and disjoint templates. Use Qwen2.5-3B, Phi-4-mini, SmolLM3, Llama-8B, and Gemma-9B; annotate correctness and equivalence independently. **Needs:** Local inference and human annotation. **Freeze:** S: residual suppression >10% of errors overall and positive evidence in eight strata; L: positive pooled evidence with consistent findings in six. **Claims:** S supports multilingual free-form generalization; L supports restricted replication; null narrows the paper to scored-answer settings. **Score:** +0.3–0.5. **Cost:** 5,000 generations and roughly 10,000 correctness judgments, plus equivalence annotation.

17. **Semantic mechanism partition, E70C — P1; share annotation with 15–16.**  
    **Question/data/models:** After equivalence grouping, how much suppression is fragmentation, genuine outvoting, or tie loss? Use independently annotated answers and frozen representative/tie rules. **Needs:** Cached analysis and targeted adjudication. **Freeze:** S: exhaustive mutually exclusive accounting, with uncertainty treatment changing main shares by ≤5 pp; L: reliable accounting on a validated 500-question subset. **Claims:** Outvoting dominance supports genuine minority loss; fragmentation dominance makes the interface central; ambiguous partitions require bounds. **Score:** +0.1–0.2. **Cost:** 6–12 hours plus adjudication.

18. **Selecting versus generating aggregation, E71 — P1.**  
    **Question/data/models:** Does synthesis add value beyond candidate selection and the same model answering directly? Use a frozen E70B subset; restricted selection, generation, direct answering, single-candidate, duplicate-candidate, and equal-compute direct-sampling controls. **Needs:** Local/API inference and human labels. **Freeze:** S: ≥1 pp over restricted selection and cost-matched direct answering; L: improvement over selection alone. **Claims:** S supports an ensemble synthesis advantage; L supports additional generative capability; null establishes no advantage. Account explicitly for correct generated answers absent from selected members using \(1-\mathrm{Acc}=A+O+S-G\). **Score:** +0.2–0.4. **Cost:** 5,000–8,000 outputs plus judgments.

19. **Execution-verified code audit — P1.**  
    **Question/data/models:** How much exact-string code suppression survives validated behavioral grouping? Use cached HumanEval/LiveCodeBench-style programs on 200–500 questions, official tests, and isolated execution. **Needs:** Cached programs and execution; no new model inference. **Freeze:** S: quantify the correction and establish positive residual suppression; L: a validated 100-question audit yielding bounds. **Claims:** Success supports behavioral suppression; large correction makes fragmentation central; inadequate tests leave equivalence unresolved. Passing the same tests alone should not automatically mean semantic equivalence. **Score:** +0.1–0.3. **Cost:** 8–20 hours plus execution.

20. **Harmonized inference-protocol audit — P1.**  
    **Question/data/models:** Do stage patterns survive consistent generation/logit scoring, natural tokenization, and option order? Use 400 fresh MCQs, the same five-model local pool, two scoring protocols, and four rotations. **Needs:** Local inference. **Freeze:** S: suppression-share differences lie within ±5 pp and key contrasts retain direction; L: suppression persists but protocol sensitivity remains. **Claims:** S supports protocol robustness; L makes protocol dependence part of the result; failure limits comparisons across inference protocols. **Score:** +0.1–0.2. **Cost:** About 16,000 item-level passes.

21. **Prospective reliable-minority test — P1.**  
    **Question/data/models:** Is independently identified reliable knowledge repeatedly outvoted? Use approximately 1,500 untouched BLEnD-style/MMLU-Redux items with Qwen2.5-3B, Phi-4-mini, and SmolLM3; four screening and eight measurement presentations. **Needs:** Local inference and item validation. **Freeze:** S: selected-member accuracy >0.80 and held-out plurality-error lower bound >0.50; L: member-versus-vote gap >10 pp with positive uncertainty. **Claims:** S establishes majority failure in the defined cohort; L establishes substantial suppression without majority failure; null leaves the stronger reliability hypothesis unsupported. **Score:** +0.1–0.3. **Cost:** Up to 54,000 member passes.

22. **Separate language from cultural content — P2.**  
    **Question/data/models:** Are differences associated with language, cultural subject matter, or their interaction? Cross 200 concepts with four languages, local/global content, and MCQ/free-form formats using the same five-model pool and bilingual validation. **Needs:** Local inference and human annotation. **Freeze:** S: prespecified interactions replicate after capability and annotation controls; L: reliable within-language descriptions only. **Claims:** Success supports specific interactions; partial remains descriptive; null prevents cultural attribution. **Score:** +0.1–0.3 if culture remains central. **Cost:** Approximately 8,000 outputs and 60–120 validation hours.

23. **Cached dense/MoE population comparison — P2.**  
    **Question/data/models:** Does answer-level suppression persist in both architecture populations on comparable questions? Use LRB flagship outputs, verified architecture metadata, and feasible capability-matched subsets. **Needs:** Cached outputs only. **Freeze:** S: scoring-robust suppression in both populations with adequate common support; L: replication only in the mixed frontier pool. **Claims:** S broadens answer-level coverage; L retains the existing mixed-pool claim; inadequate support prevents architectural comparison. No causal architecture claim follows. **Score:** +0–0.2. **Cost:** 6–12 hours.

24. **Fresh frontier replication — P1.**  
    **Question/data/models:** Do the findings persist with harmonized outputs from capable systems? Freeze six accessible snapshots from at least three providers, 600 fresh MCQs and 600 short-answer questions, shared prompts, and explicit budgets. **Needs:** API calls and human free-form labels. **Freeze:** S: residual suppression on both formats plus replication of one frozen intervention comparison; L: diagnostic replication on one format. **Claims:** S supports broader diagnostic/intervention scope; L supports format-specific diagnosis; null exposes a frontier or protocol boundary. **Score:** +0.2–0.4. **Cost:** About 7,200 member responses, aggregation controls, and annotations.

25. **Cross-model diversity versus same-model sampling — P1.**  
    **Question/data/models:** Does cross-model diversity offer more than repeated sampling of the strongest model? Use 1,000 fresh questions, three families, and matched token/reasoning budgets with four-sample self-ensembles. This extends the existing small cached control. **Needs:** Local/API inference. **Freeze:** S: cross-model intervention exceeds the strongest equal-budget self-ensemble by ≥0.5 pp with positive uncertainty; L: accuracy equivalence with a reproducible difference in loss stages. **Claims:** S supports cross-model value; L supports a diagnostic distinction; failure attributes benefits to additional sampling. **Score:** +0.1–0.2. **Cost:** 12,000–20,000 responses.

26. **Prospective cascade gate-versus-random test — P2.**  
    **Question/data/models:** Does the frozen uncertainty gate outperform random consultation on untouched data? Reuse the Llama, Qwen, and Gemma anchor configurations, but reserve fresh questions and matched consultation rates. The existing cached random-gating analyses are already completed. **Needs:** Local inference. **Freeze:** S: ≥0.5 pp over random querying with positive uncertainty and a separately powered subgroup check; L: positive but inconclusive advantage. **Claims:** S supports gate value; L is descriptive; null attributes gains chiefly to consultation and pool capability. **Score:** +0–0.2. **Cost:** Determined by paired power, likely tens of thousands of passes.

27. **Actual inference and acquisition-cost frontier — P1; P0 for efficiency headlines.**  
    **Question/data/models:** Do benefits survive token, latency, memory, monetary, calibration-acquisition, and fitting costs? Time approximately 200 representative queries across direct, weighted, judge, and cascade policies; share larger accuracy samples with other studies. **Needs:** Local/API timing and existing logs. **Freeze:** S: ≥20% measured cost reduction within 0.5 pp accuracy, or ≥0.5 pp improvement at matched cost; L: transparent trade-off curves. **Claims:** S supports a Pareto improvement; L supports a measured trade-off; failure restricts claims to response-count proxies. **Score:** +0.1–0.2. **Cost:** 8–16 hours and 1,000–3,000 timed calls.

28. **Endpoint-specific clustered power simulation — P0 before confirmation.**  
    **Question/data/models:** What sample size can test the actual policy, deficit, margin, and group structure? Use corrected per-item paired outcomes, not scenario-level dispersion. Preserve E73 and register amendments separately. **Needs:** Cached outputs only. **Freeze:** S: ≥80% simulated power with controlled error for the declared primary endpoint; L: designate the feasible study as an estimation pilot. **Claims:** Adequate power enables confirmation; insufficient power permits estimation only; an expected deficit beyond the margin argues against that non-inferiority study. **Score:** Enables credible gains rather than adding one itself. **Cost:** 4–8 hours.

29. **Fresh frozen intervention confirmation, amended E73 — P1, conditional on a defensible policy.**  
    **Question/data/models:** Does one policy achieve its declared benefit on untouched data? Freeze checkpoints, independent calibration/test questions, evaluator, comparator, acquisition model, and primary variant; sample size follows 28. **Needs:** Local/API inference; human labels if free-form. **Freeze:** S: the powered superiority or non-inferiority endpoint passes with measured costs; L: only a separately registered narrower endpoint passes. **Claims:** S supports confirmed intervention value; L supports that narrower gain; failure leaves diagnosis as an audit. **Score:** +0.3–0.6. **Cost:** Potentially 84,000–336,000 or more member responses. The current pooled v2 evidence does not justify rushing this study.

30. **Fresh confirmation of diagnostic reliability and action limits — P1; an alternative to 29.**  
    **Question/data/models:** Do stable loss measurements and limited action value replicate together? Reserve untouched outputs from 16 or 24, with independent calibration/test questions, frozen conventional policies, and explicit equivalence margins for incremental utility. **Needs:** No extra inference if reserved prospectively; otherwise local/API inference. **Freeze:** S: reliable stage estimation plus a sufficiently precise positive or equivalence result for C+D versus C; L: reliable diagnosis with inconclusive action value. **Claims:** Positive supports actionability; equivalence supports a bounded limit for the tested procedures; imprecision leaves action value open. **Score:** +0.2–0.4. **Cost:** 8–16 analysis hours plus shared data collection.

31. **Macro and low-resource-group confirmation — P1.**  
    **Question/data/models:** Do average gains conceal losses in languages or knowledge groups? Use all fresh studies, fixed groups, minimum sample sizes, and simultaneous uncertainty for declared contrasts. **Needs:** Cached analysis; additional inference/annotation only for undersampled groups. **Freeze:** S: positive macro gain and lower-quartile non-inferiority within a justified 1 pp margin; L: average benefit with subgroup effects unresolved. **Claims:** S supports group robustness; L supports average benefit only; harm requires explicitly reporting the affected groups. **Score:** +0.1–0.2. **Cost:** 6–12 hours plus targeted sampling.

32. **Provider/checkpoint transfer — P2.**  
    **Question/data/models:** Does a frozen rule transfer to an unseen provider or checkpoint generation? Use the frontier study’s policy, hold out one provider, and add two subsequently frozen snapshots on fresh questions. **Needs:** Cached analysis and API calls. **Freeze:** S: non-inferiority within 0.5 pp to calibration selection with retained incremental diagnosis value; L: diagnostic reliability transfers but action thresholds require recalibration. **Claims:** S supports policy transfer; L supports measurement transfer; failure restricts both to tested snapshots. **Score:** +0.1–0.3. **Cost:** Approximately 2,400–5,000 additional responses, or more if power requires.

33. **Independent evaluator replication — P2.**  
    **Question/data/models:** Can another evaluator reproduce the principal claim without the development history? Provide frozen scripts and protocol, then evaluate approximately 1,000 fresh questions with six models from three families; power any small method claim separately. **Needs:** Independent evaluator, local/API inference, and annotation as required. **Freeze:** S: the chosen principal finding replicates at its powered criterion; L: qualitative diagnostic replication only. **Claims:** S supports independent reproducibility; L supports qualitative transfer; failure identifies implementation or scope limitations. **Score:** +0.1–0.3. **Cost:** About 6,000 member outputs plus evaluation labor.

34. **Mixture-of-agents round-level accounting — P2, scope extension.**  
    **Question/data/models:** Where does a correct answer disappear during critique and synthesis? Use 500–1,000 fresh questions, six frontier agents, initial/critique/final outputs, and matched direct-answer controls. **Needs:** API calls and human labels. **Freeze:** S: reliable extended accounting and ≥1 pp over the strongest matched-cost control; L: reliable loss localization without a performance advantage. **Claims:** S supports useful multi-round aggregation; L extends diagnosis only; failure limits applicability to answer-selecting ensembles. **Score:** +0–0.2. **Cost:** Roughly 10,000–20,000 calls plus judgments.

35. **Matched base/instruct checkpoint comparison — P2.**  
    **Question/data/models:** Does instruction tuning change suppression beyond capability? Use three matched base/instruct pairs, such as Qwen2.5-3B, Llama-3.1-8B, and Mistral-7B lineages, on 1,500 shared MCQs with harmonized scoring and calibration-only ensemble construction. **Needs:** Local inference. **Freeze:** S: a capability-adjusted ≥2 pp contrast with consistent direction in all three pairs; L: a reproducible within-family contrast in two. **Claims:** S supports a tuning-associated pattern; L is family-specific; null removes the current name-based speculation. Causal attribution still requires care. **Score:** +0–0.2. **Cost:** Approximately 9,000 member passes plus analysis.

36. **Decoder-faithful nearest-method comparisons — P2; P1 if competitive claims are strengthened.**  
    **Question/data/models:** Does the coverage-retention result survive the original decoder and learned aggregation components omitted by the current adaptations? On HELM and LRB, compare the MI method with its MAP decoder and the complementary-agent approach with its intended truth-prediction/aggregation components. E66’s DFPE reproduction is already completed. **Needs:** Cached analysis where sufficient; local/API inference and labels for generated outputs. **Freeze:** S: the principal retention conclusion survives both faithful comparisons; L: survives one, with the other reported as a boundary. **Claims:** Success broadens method relevance; reversal makes decoder choice central; unavailable reproductions remain an explicit limitation. **Score:** +0.1–0.3. **Cost:** 16–40 engineering hours, plus potentially thousands of aggregation calls.

I would not add internal MoE routing experiments to this paper’s required program. Internal experts do not supply the independently scored candidate answers assumed by this decomposition; that investigation would need a separate definition and research question.
