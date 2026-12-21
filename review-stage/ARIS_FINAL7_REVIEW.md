Score: 8/10  
Verdict: almost

The paper is now a credible ACL empirical audit. The restructuring helps: matched-pool controls and the diagnosis-versus-remedy qualification have reached the body, and E82 adds a useful explanation of the coverage reversal. Remaining blockers concern evaluator validity and interpretation, rather than another positive experimental result.

I reviewed the requested files and stored artifacts at current HEAD `f1a5a04`, including the later E88/E89 additions. No models were run and no files were changed. This is a direct, same-family review with provisional assurance; PDF layout and external bibliography accuracy were not revalidated.

**Part 1. Ranked remaining weaknesses**

1. **E85 reintroduces first-stage leakage into threshold calibration. Blocks submission of its current calibrated estimates and intervals.**

   In [e85_analysis.py](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e85_analysis.py:23), each evaluation fold’s threshold is fitted using cached E31 predictions from the other outer folds. Those predictions were produced by first-stage stackers trained on data that include the current evaluation fold.

   Thus, although the threshold never directly receives that fold’s outcomes, its training candidate identities, score differences and recovery/destruction labels can depend on them. This repeats the nesting problem that E76 repaired.

   The numerical discrepancy between comparators is consequently substantive:

   | Stacker rule | Gain over plurality |
   |---|---:|
   | Fixed `dp > 0` | +1.49 pp |
   | E76, threshold fitted using inner-fold pairs | +1.37 pp |
   | E85, threshold fitted using other outer-fold pairs | +1.20 pp |

   **Minimum fix:** Use the already stored fixed-zero-threshold results as descriptive estimates: QC **+1.08**, direct restricted **+3.12**, stacker **+1.49 pp**. Remove the calibrated inferential claims until thresholds are fitted inside the proper outer-training construction. Recompute uncertainty from cached decisions; new inference is unnecessary for that minimum fix.

   **Pair-order audit:** E85 correctly randomises which candidate is mentioned first and stores logits consistently as `[a0, a1]`; I found no reversed-sign defect. One random presentation per pair does not establish order invariance, but that is a limitation, not a submission blocker.

2. **The abstract still gives the wrong explanation for the coverage-induced accuracy loss. Blocks the current explanatory claim.**

   The abstract says voted accuracy falls “because the answers it adds are mostly suppressed.” E82 shows that newly covered questions make a **positive**, albeit tiny, accuracy contribution. The losses occur on questions both selectors cover.

   The body’s new [E82 paragraph](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:163) largely captures this, but overstates singleton membership:

   | HELM, \(k=3,5,8\) | Stored values |
   |---|---|
   | Accuracy change | −0.90, −2.03, −3.36 pp |
   | Coverage change | +1.05, +1.80, +2.02 pp |
   | Newly covered accuracy contribution | +0.071, +0.071, +0.064 pp |
   | Persistently covered contribution | −0.91, −2.06, −3.42 pp |
   | Correct supporters on newly covered questions | 1.04, 1.24, 1.61 |

   **Minimum fix:** Replace the abstract’s explanation with:

   > Coverage selection adds answers that plurality rarely retains, while weakening consensus on questions both selectors already cover.

   Replace “the added correct answer is a lone supporter” with the measured thin-support description. Newly covered accuracy is **2.5–3.7%**, more precisely than “3–4%.”

   **Evaluator audit:** The four cohorts are mutually exclusive and exhaustive; selection and rankings use calibration data; the accounting identity is sound. Two unused diagnostics need correction before reuse: `retention_old` returns misleading values for uncovered cohorts, and `tie = (m == w)` is not a general vote-tie detector when correct free-form answers occupy distinct strings. Neither invalidates the reported HELM cohort accounting.

3. **E83’s enumeration is sound under its assumptions, but its input screen and mechanistic attribution remain incomplete. Blocks the strong attribution wording.**

   The enumeration correctly considers all \(3^{\#wrong}\) assignments and implements calibration-rank tie resolution. The empirical redraw correctly samples the three non-gold options with a **0.5 pseudocount**. The principal stored quantities match Appendix K.

   Three qualifications matter:

   - The parsed-answer screen applies to the sampled **initial pool**, not all members of the original benchmark pool.
   - The empirical frequencies include the selected members themselves and use held-out correctness labels. This is acceptable for a retrospective diagnostic, but it does not independently identify distractor attractiveness as the source of the observed concentration.
   - The HELM cache contains **65 correctly scored responses differing from the stored gold letter across four questions**. Two of those questions also pass a full-pool parsed-answer screen. E83 does not exclude this exception to its single-correct-letter assumption. I have not established their contribution to the stored scenario aggregates.

   **Minimum fix:** Say that the fitted empirical-distractor redraw **reproduces 57–64% of the observed-to-uniform suppression gap**. Remove “most of the concentration comes from” and the corresponding residual-source attribution. Specify the initial-pool screen and exclude inconsistent-correct-letter questions from any retained exact-state comparison.

   The permutation result is correctly near-invariant rather than exactly invariant: member-rank tie-breaking can change.

4. **E84 separates its halves correctly, but its LRB holdouts are not question-disjoint. Blocks an unseen-question transfer interpretation, not the descriptive comparison.**

   I found **no within-split feature/outcome leakage**: mechanistic features, ranking, dependence and plug-in retention use half A; retention outcomes use half B.

   However, [E84’s benchmark holdout](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e84_mechanistic_regime.py:52) trains on the other LRB pool. The pools share **1,434 questions**. The E78 exclusion was not carried into E84.

   E86 does not certify this construction. It checks `grouped_split`’s 80/20 splits, whereas E68/E84 construct their own 50/50 splits. Its stored results correctly show shared groups by design; its documentation and the statistics report overstate coverage of the audit.

   **Minimum fix:** Explicitly identify E84 as benchmark-pool holdout with shared-question exposure for LRB, or exclude the other LRB pool and recompute the cached analysis. Restrict E86’s certification to the splits actually checked.

   The reported MAEs and **37% improvement / 23–158% deterioration** agree with JSON. Also clarify that `plugin_only` is a fitted linear predictor using measured retention, not simply the unadjusted calibration estimate.

5. **E87 supports a bounded negative result, not semantic validation. Does not block submission with the current narrow scope.**

   I found no correctness-label leakage into grouping: the judge receives question and answers; human labels score the resulting representative afterward.

   Nevertheless, connected components can merge answers that the judge directly judged non-equivalent. Reading the cached pair scores and annotations confirms mixed yes/non-yes clusters under the main scoring convention at both margins. These are properties of the implemented grouping procedure, not independently validated semantic equivalence.

   Two reporting corrections are needed:

   - The strict setting has the **same accuracy** as normalisation, not identical grouping: **4.095 versus 4.245 classes per item**.
   - The claimed E87 protocol “addendum” is absent from `e85_protocol.md`. The results correctly call E87 post hoc; preserve that designation.

   **Minimum fix:** Describe this as one model-based grouping pilot, disclose transitive closure and the fixed representative order, and retain the conclusion that neither tested margin improved observed accuracy over normalisation.

6. **Several conclusions remain stronger than their controls establish. Blocks those sentences, not the central audit.**

   In Appendix K:

   - QC versus candidates-only changes the question, option context and task framing. It establishes a prompt-condition difference, not an isolated causal effect of using the question.
   - E89’s aggregator-minus-direct interval includes zero. That supports **no detectable incremental benefit from member answers**, rather than proving the entire gain “comes from the stronger model.”
   - The action-policy null supports **no reliable incremental improvement under the tested policies**, rather than a general conclusion that diagnosis cannot identify remedies.

   **Minimum fix:** Apply those bounded formulations consistently to the manuscript and claims register. Update the tracker’s completed-work status and compute disclosures for E85/E87/E89. The existing body sentence “showed no reliable regret reduction” is appropriately calibrated.

**Number check.** Apart from the interpretation issues above, the principal new Appendix K figures match their JSON: E81’s 16.0% missed headroom, E83’s suppression levels, E84’s errors, E85’s stored calibrated estimates, and E87’s 37.0/38.5/36.0/38.5% accuracies. Two minor corrections remain: flagship E82 reaches **+0.4003 pp**, so use “about 0.4,” and the newly covered accuracy contribution at \(k=8\) rounds to **+0.06**, not +0.07 pp. Round 6’s E76 language-bootstrap denominator and E79 reporting fixes are present.

**Part 2. Most valuable manuscript change**

Make **availability versus retention** the paper’s organising result, with E82 as the central explanatory evidence.

The previous round’s requested matched-pool and remedy controls have now reached the body. The next useful change is therefore a replacement, not another addition: replace some selector inventory and robustness detail with a compact E82 table showing coverage gain, accuracy change and the contribution from persistently covered questions. Align the abstract and contribution bullet with that evidence. Keep the cascade compressed and leave E83–E87’s exploratory analyses mainly in the appendix.

I would favour the title:

> **Availability Is Not Retention: Auditing Correct-Answer Loss in LLM Ensembles**

Retitling is optional; correcting the explanation is necessary.

Only these additional studies look worth prioritising. Evaluator repairs above are corrections to existing analyses, not new experimental packages.

| Priority | Remaining experiment and question | Data needs | Approximate cost |
|---|---|---|---|
| **P1** | **Complete independent semantic grouping.** How much suppression survives genuine meaning-based grouping, and where does E87 merge incorrectly? E88’s task exists, but no scored result is present. | Cached 200 items; two independent qualified annotators, with adjudication. No model/API inference. | Roughly 20–40 annotation hours, plus adjudication. |
| **P2** | **Execution-based code validation.** How much of E64’s oracle upper bound is attainable with functional grouping? This extends the AST and oracle analyses rather than repeating them. | Cached HumanEval/MBPP outputs, compatible task tests, isolated execution; human review of ambiguous cases. | Several engineering days; no new model inference initially. |
| **P2, after reframing** | **Fresh confirmation of the availability–retention trade-off.** Does the fixed coverage selector again increase availability while degrading retention on untouched questions? | Fresh questions and an independent calibration set; cached outputs only if genuinely untouched, otherwise local inference or API. | A pilot of 1,000–2,000 questions × 5–8 models; final size from paired, group-aware power analysis. |

Do not rerun generic question-aware judging, challenger-headroom analysis or generative aggregation: E85, E81 and the later E89 already address those questions. No additional positive experiment is required to submit the bounded audit once the reporting and evaluator issues are resolved.
