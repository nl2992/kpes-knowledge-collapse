1. `paper/main.tex`, line 52  
   **OLD** `This paper asks a narrower, measurable question, namely \emph{when an ensemble fails, at which stage is the correct answer lost?}`  
   **NEW** `We ask \emph{when an ensemble fails, at which stage is the correct answer lost?}`  
   **Rule** Lead with the research question without self-minimising framing.

2. `paper/main.tex`, line 35  
   **OLD** `The headroom is large, but little of it is realised.`  
   **NEW** `The tested methods realise a small share of the oracle headroom.`  
   **Rule** State the finding directly while preserving the limited recovery.

3. `reports/final_claims_register.md`, line 17  
   **OLD** `Not claimed: cultural homogenisation, cross-lingual behaviour, larger models, causal effects of selection, execution-verified code suppression.`  
   **NEW** `The claims concern descriptive measurements of answer availability, selection and retention in the evaluated model pools.`  
   **Rule** Replace a blanket disclaimer with positive scope; retain specific methodological limitations in their existing locations.

4. `paper/main.tex`, line 202  
   **OLD** `These are retrospective development analyses. Languages are held out, but the data were inspected while the stacker was built, so they serve as development evidence.`  
   **NEW** `These retrospective development analyses hold out whole languages and use data inspected during stacker construction.`  
   **Rule** State the development design once, directly, while preserving its retrospective status.

5. `paper/main.tex`, line 467  
   **OLD** `(temperature fitted on the calibration split, fixed as the primary aggregator before the run but after the E90 results were known, so this is a remedy and not independent confirmation)`  
   **NEW** `(temperature fitted on the calibration split; primary aggregator fixed before the run, after the E90 results were known)`  
   **Rule** Preserve the timing that determines evidential status without repeating a defensive interpretation.

6. `paper/main.tex`, line 465  
   **OLD** `This is one benchmark with weak members, so it serves as a check and not as a general confirmation.`  
   **NEW** `This check covers one benchmark with weak members.`  
   **Rule** Express the necessary generalisation limit as positive scope.

7. `paper/main.tex`, line 78  
   **OLD** `The terms are defined by scored correctness on benchmark items, and one correct response is weak evidence that a model reliably knows the answer (\S\ref{sec:reliability}).`  
   **NEW** `The terms measure scored correctness on benchmark items; reliability is assessed across repeated presentations (\S\ref{sec:reliability}).`  
   **Rule** Define the operational measure and reliability assessment directly.

8. `paper/main.tex`, line 248  
   **OLD** `One use held up, since a strong anchor that consults small members when unsure beat the anchor on two unseen sets (\S\ref{sec:anchor}).`  
   **NEW** `The anchor cascade beat its anchor on two unseen sets (\S\ref{sec:anchor}).`  
   **Rule** Lead with the measured result instead of describing it as a surviving defence.

9. `README.md`, line 5  
   **OLD** `Ensembles of language models are often proposed as a remedy for homogenisation: if models fail differently, a pool should keep knowledge that any single model loses. We trace where ensemble errors come from. Every ensemble error falls into one of three stages:`  
   **NEW** `Ensembles of language models are often proposed as a remedy for homogenisation. If models fail differently, a pool should keep knowledge that any single model loses. We trace where ensemble errors come from. Every ensemble error falls into one of three stages.`  
   **Rule** Present the argument directly and remove prose colons.

10. `README.md`, line 18  
    **OLD** `Yes for availability on MMLU: greedy coverage raises`  
    **NEW** `On MMLU, greedy coverage raises`  
    **Rule** Lead with the scoped finding instead of a rhetorical answer.

11. `paper/main.tex`, line 327  
    **OLD** `Every $Q_{\mathrm{rel}}$ estimate above shares a flaw, since the same 12 presentations pick the reliable member and measure the plurality error.`  
    **NEW** `Every $Q_{\mathrm{rel}}$ estimate above uses the same 12 presentations to select the reliable member and measure plurality error, coupling selection with measurement.`  
    **Rule** Explain the methodological problem precisely without self-undermining language.

12. `paper/main.tex`, line 305  
    **OLD** `We read this as a diagnostic. On MMLU, the data do not support a risk of ``hidden'' higher-order collective failure beyond pairwise statistics.`  
    **NEW** `On MMLU, this diagnostic finds no evidence of ``hidden'' higher-order collective failure beyond pairwise statistics.`  
    **Rule** State the scoped negative finding directly.

13. `paper/main.tex`, line 134  
    **OLD** `Two checks address whether suppression is a scoring artefact (runs \texttt{e09\_audit\_normalisation} and \texttt{e10\_scoring\_audit}; the first uses all questions and the eight most accurate models, so it differs from the split-based numbers above).`  
    **NEW** `Two scoring audits (\texttt{e09\_audit\_normalisation} and \texttt{e10\_scoring\_audit}) check the error partition and sensitivity to answer normalisation; the first uses all questions and the eight most accurate models, separately from the split-based estimates above.`  
    **Rule** Lead with what the audits examine while preserving the design difference.

14. `paper/main.tex`, line 313  
    **OLD** `The suppression share and the cost of plurality are thus larger in the imbalanced full pool (the model groups also differ in inference protocol), but suppression persists in every matched pool; these observational comparisons do not isolate imbalance.`  
    **NEW** `The suppression share and the cost of plurality are larger in the imbalanced full pool, and suppression persists in every matched pool. These observational comparisons combine imbalance with differences in inference protocol.`  
    **Rule** Separate the finding from the confounding condition without implying causality.

15. `paper/main.tex`, line 326  
    **OLD** `This rules out neither a small effect nor other forms of cultural dominance.`  
    **NEW** `The interval permits a small effect; the contrast tests the suppression tie-break.`  
    **Rule** Specify uncertainty and the tested construct instead of listing unexcluded interpretations.

16. `paper/main.tex`, line 330  
    **OLD** `The picked member stays far more accurate than the vote, and most of the vote's errors are suppression, but a majority plurality failure is not established.`  
    **NEW** `The picked member is more accurate than plurality, and most plurality errors are suppression. Majority plurality failure remains unestablished.`  
    **Rule** State the observed advantage and unresolved hypothesis separately.

17. `paper/main.tex`, line 345  
    **OLD** `We prefer the corrected convention, which passes the contextual token check with no mismatches, and keep the preregistered results above as registered.`  
    **NEW** `We report the corrected convention, which passes the contextual token check with no mismatches, alongside the preregistered results.`  
    **Rule** Describe the reporting choice without negotiating its justification.

18. `paper/main.tex`, line 376  
    **OLD** `, so it does not count as a method gain.`  
    **NEW** `; the pooled interval includes zero.`  
    **Rule** Replace authorial adjudication with the statistical qualification supporting it.

19. `paper/main.tex`, line 475  
    **OLD** `We did not retune $\epsilon$; a tuned threshold could behave differently.`  
    **NEW** `The experiment uses the published $\epsilon$ settings throughout.`  
    **Rule** State the tested parameter scope instead of speculating about untested alternatives.

20. `paper/main.tex`, line 497  
    **OLD** `Plurality still does not beat the best single model, however, the sample is small (200 questions), and the two labellings differ by 14.5 points, so this is a bounded post hoc check of the main-text accounting.`  
    **NEW** `On this post hoc sample (200 questions), plurality is below the best single model under both labellings, which differ by 14.5 points.`  
    **Rule** Preserve the negative result and sample limits in a direct factual statement.

21. `paper/main.tex`, line 493  
    **OLD** `One anchor, members up to 3.8B parameters, multiple choice only; no stronger single model of the cascade's parameter count was available.`  
    **NEW** `The initial comparison uses one anchor and members up to 3.8B parameters on multiple-choice questions, with no stronger single model available at the cascade's parameter count.`  
    **Rule** Lead with the comparison design while retaining the missing-control limitation.

22. `paper/main.tex`, line 447  
    **OLD** `neither a small nor a substantial share by the 10\% and 25\% marks we set beforehand (E81).`  
    **NEW** `between the prespecified 10\% and 25\% marks (E81).`  
    **Rule** State the threshold position directly instead of defining it through two negations.

23. `paper/main.tex`, line 461  
    **OLD** `In this setting the recoverable gain is associated with the stronger model and not with the pairwise comparison, and the 8B reference is not cost matched to the 3B members.`  
    **NEW** `In this setting the recoverable gain is associated with the stronger model; the comparison uses an 8B reference and 3B members at unmatched cost.`  
    **Rule** State the attribution and cost limitation directly.

24. `paper/main.tex`, line 467  
    **OLD** `It does not beat the calibration-best member of each initial pool on the second set`  
    **NEW** `It scores below the calibration-best member of each initial pool on the second set`  
    **Rule** Express the measured deficit directly.

25. `paper/main.tex`, line 469  
    **OLD** `It mostly returns the top-$k$ set, so it avoids the harm without adding a gain.`  
    **NEW** `It mostly returns the top-$k$ set and adds no accuracy gain.`  
    **Rule** State the selector behaviour and negative outcome without defensive success framing.

26. `paper/main.tex`, line 479  
    **OLD** `more than the 4.0-point gain in \S\ref{sec:agg}; because it is a sensitivity setting.`  
    **NEW** `compared with the 4.0-point gain in \S\ref{sec:agg}; this comparison uses a sensitivity setting.`  
    **Rule** State the comparison and its evidential status without an apology-like fragment.

27. `paper/main.tex`, line 226  
    **OLD** `The benefit depends on the anchor being weaker than the pool it consults: with two stronger anchors (Qwen2.5-7B, Gemma-2-9B) the cascade shows no detectable gain.`  
    **NEW** `The gain appears with the weaker anchor. With two stronger anchors (Qwen2.5-7B, Gemma-2-9B) the cascade shows no detectable gain.`  
    **Rule** Report the observed scope and null result directly, without a prose colon.

28. `paper/main.tex`, line 423  
    **OLD** `so pool absence describes that pool and is not comparable across benchmarks.`  
    **NEW** `so pool absence is interpreted within that benchmark's model pool.`  
    **Rule** Express the comparison boundary as positive scope.

29. `paper/main.tex`, line 398  
    **OLD** `We read this descriptively as worst-group instability consistent with selection overfitting.`  
    **NEW** `This descriptive pattern shows worst-group instability consistent with selection overfitting.`  
    **Rule** State the interpretation directly while retaining its qualified causal status.

30. `paper/main.tex`, line 306  
    **OLD** `Subsets that fail together more than pairwise statistics predict are, if anything, slightly less suppressed.`  
    **NEW** `Subsets with greater excess joint failure have slightly lower suppression.`  
    **Rule** Replace rhetorical hedging with the observed association.

31. `paper/main.tex`, line 311  
    **OLD** `Shared wrong answers, however, mostly follow the option content.`  
    **NEW** `Shared wrong answers mostly follow the option content.`  
    **Rule** Remove an unnecessary contrast transition.

32. `paper/main.tex`, line 341  
    **OLD** `In this pool, ensembling recovers what plurality loses but shows no detectable accuracy gain over the strongest member (equal accuracy can hide different retained items).`  
    **NEW** `In this pool, ensembling recovers plurality errors with no detectable accuracy gain over the strongest member.`  
    **Rule** Preserve the null result while removing a redundant explanatory aside.

33. `README.md`, line 24  
    **OLD** `Is it just capability imbalance?`  
    **NEW** `How does suppression vary with capability imbalance?`  
    **Rule** Frame the question around the measured relationship instead of an imagined objection.

34. `README.md`, line 7  
    **OLD**
    ```text
    - **pool absence**: no pool model is right,
    - **selection omission**: a pool model is right and none is selected, and
    - **aggregation suppression**: a selected model is right and the aggregate answer is wrong.
    ```
    **NEW**
    ```text
    - **pool absence** means no pool model is right,
    - **selection omission** means a pool model is right and none is selected, and
    - **aggregation suppression** means a selected model is right and the aggregate answer is wrong.
    ```
    **Rule** State the definitions directly without prose colons.

35. `reports/final_claims_register.md`, line 2  
    **OLD** `Each row: claim, status, evidence file, scope limit. Status: supported / narrow / not supported / descriptive. Numbers are from the committed JSON.`  
    **NEW** `Each row gives the claim, status, evidence file and scope limit. The statuses are supported / narrow / not supported / descriptive. Numbers are from the committed JSON.`  
    **Rule** Use direct sentences without prose colons.

36. `reports/final_claims_register.md`, line 18  
    **OLD** `Known protocol deviations: `reports/protocol_deviations.md` (D1 token check waived; E14 uses 5 models, not the 8 planned).`  
    **NEW** `Protocol deviations are recorded in `reports/protocol_deviations.md` (D1 token check waived; E14 uses 5 models against the 8 planned).`  
    **Rule** Preserve protocol transparency in calm factual language without a prose colon.

37. `reports/final_claims_register.md`, line 9  
    **OLD** `Cost: ensembles of cheaper models`  
    **NEW** `At matched cost, ensembles of cheaper models`  
    **Rule** Lead with the comparison condition without a prose colon.

38. `reports/final_claims_register.md`, line 11  
    **OLD** `Reliable singletons: plurality wrong on`  
    **NEW** `Among reliable singletons, plurality is wrong on`  
    **Rule** State the measured population and outcome as a direct clause.

39. `reports/final_claims_register.md`, line 29  
    **OLD** `- Incremental value without base_cal_acc, question-disjoint LRB training and partition-local shuffles (E78): still no reliable gain from the stage shares (e74_results.md addendum). Appendix K.`  
    **NEW** `- Incremental value without base_cal_acc, question-disjoint LRB training and partition-local shuffles (E78). Stage shares give no reliable incremental gain (e74_results.md addendum). Appendix K.`  
    **Rule** Preserve the null finding while removing rhetorical persistence and the prose colon.

40. `reports/final_claims_register.md`, line 30  
    **OLD** `- E73 amendment note (e73_amendment_note.md): the frozen plan is unsuitable as a confirmatory study of the single-threshold rule.`  
    **NEW** `- E73 amendment note (e73_amendment_note.md). The frozen plan is unsuitable for confirming the single-threshold rule.`  
    **Rule** State the necessary design limitation directly without a prose colon.

- **Must stay — `paper/main.tex`, line 77**  
  `The aggregator is assumed to choose among the selected members' answers.`  
  Reason — This assumption determines the validity of the error decomposition.

- **Must stay — `paper/main.tex`, line 202**  
  `It met none of these.`  
  Reason — The prospective test missed every stated success criterion; removing this would obscure the negative result.

- **Must stay — `paper/main.tex`, line 330**  
  `No lower bound exceeds .50.`  
  Reason — This finding prevents interpreting the held-out analysis as establishing majority plurality failure.

- **Must stay — `paper/main.tex`, line 437**  
  `Their intervals treat ensembles or items as independent although the models and questions are shared, so they understate dependence and the split-wise signs carry the evidence.`  
  Reason — Shared models and questions materially affect uncertainty interpretation.

- **Must stay — `paper/main.tex`, line 465**  
  `The rule chose expansion in all 300 scenarios because pool absence was at least half of the error, so its aggregation branch was never tested and the gain over the status quo reflects pool expansion, with no benefit over always expanding.`  
  Reason — This identifies the tested branch and prevents attributing expansion gains to successful remedy selection.
