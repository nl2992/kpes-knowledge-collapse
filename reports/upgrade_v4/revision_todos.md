# KPES upgrade v4 tracker (7.5 to 8.5), started 2026-12-20

Source: the external ACL 2027 evaluation pasted by the user on 2026-12-20 (14-item checklist, work packages E68 to E73, conditional trees). The user authorised everything doable without further asking and asked for lenient success bars. Bars are set once, in each protocol file, before the run. A result that misses its bar is reported as measured and routed through that work package's conditional tree. Nothing is tuned after scoring.

Rules for the loop. One item at a time. Tick only after checking against the stated success criterion. Protocol file first, then the run, then the results file. Never edit a frozen protocol after scoring. Disclose post hoc work. After any prose change run paper-polish then pre-submission-reviewer. Body stays at 8 pages. No colons in prose, no em-dashes, no "we do not claim" phrasing, state scope positively. Commit locally per finished item; plain pushes only, never force.

## Checklist (mandated, 14 items)

P0 immediately
- [x] C1 (bib kim2026agreement, Related Work sentence) Add "Agreement Is Not Truth" (EMNLP 2026 Main, Kim, Lee, Lee; 2026.emnlp-main.631) to the literature and novelty audit
- [x] C2 (2026-12-20, E31b: .649 [.632,.666] versus .555 [.523,.586] on overridden pairs; paper text pending in C14) Report the E31 decision-relevant AUROC (overridden pairs) alongside the broader AUROC
- [x] C3 done 2026-12-20 (statistics_audit_v4.md, e86_split_audit.json, E79 dependence-aware bootstrap) Complete remaining micro/macro, bootstrap and split-overlap audits
- [x] C4 done 2026-12-20 (LRB Findings of ACL 2026 verified, ACL Anthology 2026.findings-acl.1881 added to the bib; compute and human-annotation entries updated in responsible_nlp_checklist.md; licence rows and the provider terms for earlier API outputs remain flagged there) Verify bibliography, responsible NLP checklist and actual compute usage

P0 cached experiments
- [x] C5 (run 2026-12-20, e68_results.md) E68A matched small/frontier pool comparison on shared questions
- [x] C6 (run 2026-12-20; S1 as written not met, S2 and S3 met, see e68_results.md) E68B failure-regime map under capability and diversity controls
- [x] C7 (run 2026-12-20 plus validation; E69-a/b/c not met, see e69_results.md) E69 diagnosis-guided intervention versus calibration-accuracy selection

P0 language validity
- [x] C8 (run 2026-12-20, e70a_results.md; E70A-a not met, E70A-b met) E70A lexical answer clusters (the human groups added no merges, so semantic validation is open)
- [~] C9 BLOCKED on two human annotators and fresh model outputs E70B fresh multilingual free-form evaluation

P1 conditional
- [~] C10 NOT RUN, generated answers need new human labels and new inference (recorded in final_claims_register.md) E71 answer-selecting versus generative aggregation with matched controls
- [x] C11 (cached-feature version 2026-12-20, e72_results.md; criteria not met, I5 judge arm needs new inference) E72 incremental information sets at matched cost

P1 confirmation
- [x] C12 (frozen in e73_frozen_plan.md) Freeze the strongest new hypothesis, compute statistical power
- [x] C13 done as one fresh benchmark check (E90 MMLU-Pro, 9 models, frozen protocol e90_protocol.md, results e90_results.md): non-inferior on the non-MMLU-derived set, 1.5-point gain missed, aggregation branch untested, H4 not run; not a general confirmation

P0 submission
- [~] C14 partial (appendix K added, section 7 and Related Work updated, body 8 pages); polish, pre-submission review and ARIS round 3 (8/10 almost) done, fixes applied Restructure and independently review the revised manuscript

## Work packages and success criteria (verbatim targets, lenient reading allowed only where the roadmap says "at least one of")

E68 (C5, C6). Matched-pool frontier comparison on the four shared LLMRouterBench datasets, matching questions, pool size and ensemble size. Factorial controlled ensembles (size 3/5/8; pool size 10/20/40/full; capability band; capability imbalance low/med/high; family diversity; joint error dependence; aggregators plurality, calibrated weighting, probability averaging, stacker). Measure pool absence, selection omission, suppression, conditional retention given a correct selected answer, net accuracy, recovery and destruction. Success: at least two distinct reproducible failure regimes; differences persist after capability matching; a prespecified model predicts retention or suppression on held-out datasets or model families better than accuracy-only prediction. Tree: yes, build a quantitative regime model and test transfer; partial, find what explains the interaction and limit the claim; no, reframe as capability confounding.

E69 (C7). Diagnosis-guided intervention selection from calibration statistics only. Dominant bottleneck maps to intervention (pool absence expand pool; selection omission complementarity-aware selection; suppression change aggregator; mixed joint). Comparators: always expand, always strongest model, always coverage, always weighted aggregation, random, calibration-accuracy-best, KPES-guided, oracle (upper bound only). Metric: intervention regret. Success, at least one of: regret down at least 20 percent relative to calibration-accuracy selection with positive interval; at least +1 pp over the strongest deployable comparator at matched cost; non-inferior accuracy at lower measured cost. Tree: strong gain freeze and validate on unseen pools; weak gain split by regime; cost gain only reframe as efficient allocation; no gain report diagnostics only.

E70 (C8, C9). E70A compare exact-string, normalised, automatically clustered semantic, human-validated semantic and gold-assisted oracle plurality, with no gold labels in the deployable clustering. E70B fresh free-form multilingual set of 500 to 1,000 questions, 8 to 12 languages or regions, 5 to 8 models from at least three families, two annotators with adjudication. E70C split suppression into fragmentation, genuine outvoting and tie-break loss. Success: nontrivial genuine suppression after clustering; adequate annotation reliability with uncertainty from ambiguous answers; replication on independent questions. Tree as in the roadmap.

E71 (C10). Extended accounting 1 - Acc = A + O + S - G. Compare plurality, calibrated voting, semantic voting, LLM judge restricted to selecting, LLM aggregator allowed to generate, same aggregator answering directly, duplicate-candidate and single-candidate controls.

E72 (C11). Information sets I0 to I5 plus oracle; AUROC on single-correct and disagreement populations, calibrated override-rate matched metrics, recovery and destruction, net gain over probability averaging, headroom captured, incremental cost. Success: at least 15 to 20 percent of headroom, or at least +1 pp over the strongest same-information baseline with an interval excluding zero, surviving the stronger-standalone-model control.

E73 (C12, C13). Fresh frozen confirmation. Freeze hypothesis, pool and checkpoints, selector and aggregator, semantic matching, calibration set, primary endpoint, budget and comparator, minimum effect, analysis, secondary outcomes with multiplicity correction. Recompute the sample size for the actual endpoint (reference: about 3,300 items for +2 pp, about 13,200 for +1 pp). Do not reuse E48 or E49 as untouched confirmation data.

## Manuscript restructuring (C14)
Abstract leads with diagnosis plus the strongest new validated result; introduction emphasises intervention allocation; framework gains the generative extension if E71 completes; setup gains matched-capability, matched-cost and semantic controls; error decomposition gains E68; selection and aggregation gain E69 and compress the selector comparisons; identification gains E72 and the decision-relevant AUROC; reliability and validity promote E70; most of the anchor cascade moves to the appendix; related work adds Agreement Is Not Truth and sharper competitor contrasts (ARBITER, diversity audit, gain-source, LLMRouterBench); discussion states when each intervention is warranted.

## Log
- 2026-12-20 tracker created.
- 2026-12-20 E31b, E68, E69 run and written up (e68_results.md, e69_results.md). E69 criteria not met; reported per the no-gain branch.
- 2026-12-20 E70A run (semantic reaggregation): V2 recovers 14 percent of the exact-to-oracle gap; suppression stays 24 to 32 percent of error.
- 2026-12-20 E72 cached version run (no reliable incremental gain under the evaluated estimators); E73 plan and power frozen; C9 and C13 recorded as blocked on human or data resources.
- 2026-12-20 ARIS round 3 scored 8/10 almost; applied the E70A sample size correction (200 items), E69 development versus validation attribution, explicit unmet-criteria wording and dependence disclosure in Appendix K.
- 2026-12-20 E69b recalibrated rule: tau stays 0.50, size-specific rule is non-inferior to calibration-accuracy selection (E69-c met), E69-a and E69-b not met (e69b_results.md).
- 2026-12-20 ARIS round 4 P0 package on cached outputs (E74 tournament, incremental value, stage-action map, cost; E75 calibration size; E76 nested E72 ladder; E77 regime baselines and denominator stress; protocol e74_protocol.md, results e74_results.md). Positive: diagnosis estimable from about 500 labels, suppression to weighted voting replicates, 49% fewer calibration outputs within 0.5 pp on HELM. Not met: regret reduction against calibration-accuracy selection, incremental value of the diagnosis over capability features, nested information ladder, regime model against strong baselines. Appendix K and Discussion updated.
- 2026-12-20 ARIS round 5 scored 8/10 almost (review-stage/ARIS_FINAL5_REVIEW.md). Applied its wording fixes (stages locate the loss and suggest a remedy class, accounting assumption, no-reliable-gain wording, initial-pool single model, acquisition-model cost wording, abstract sentence), ran E75b (separated samples and default baseline: dominant-stage identification is matched by a default) and E78 (question-disjoint training, protocol feature set, partition-local shuffles: still null), wrote e73_amendment_note.md. Body stays 8 pages. Outstanding from ARIS: dependence-aware uncertainty, independent semantic annotation (E70B), question-aware identification with a direct-answer control, fresh confirmation after a revised registration.
- 2026-12-20 E79 (question and group bootstrap, language-cluster bootstrap for E76) and E80 (wrong-answer collision counterfactual) run per e80_protocol.md. Signs and interval classes survive; collisions explain 15 to 26% of suppression (lenient bar met, main bar not). Appendix K updated; body stays 8 pages.
- 2026-12-20 ARIS round 6 scored 8/10 almost (review-stage/ARIS_FINAL6_REVIEW.md). Corrected E80 (HELM and CulturalBench only, sensitivity wording), E76 language bootstrap denominator, E79 claim (frontier deficit becomes inconclusive, widths 1.6 to 5 times), E75b default labelled retrospective, E78 caveats; restored the Discussion sentence and compressed the cascade. The restructuring instructions in the C14 section above are superseded by the audit framing (stages locate loss, do not choose remedy).
- 2026-12-20 E81 run (challenger-generation headroom 16.0%, between the pre-set marks). C14 restructuring applied: the anchor cascade section is compressed to one paragraph with its results moved to App. anchorapp, and the matched-pool and remedy-choice findings are promoted into Section 4. Body stays 8 pages.
- 2026-12-20 User roadmap received (explain coverage reversal, repair collisions, mechanistic regime model, question-aware identification, semantic annotation, generative accounting). Ran E82 (coverage-transition cohorts), E83 (repaired collision mechanism), E84 (mechanistic regime model, criterion not met), E86 (split audit); E85 judge scoring started.
- 2026-12-20 E85 (question-aware judge vs direct-answer control: criterion not met, gain comes from the stronger model) and E87 (model-based equivalence on BLEnD: no gain over normalisation) run and written into Appendix K. Not done: independent human semantic annotation (needs annotators), generative aggregation compute accounting, fresh prospective confirmation (needs fresh data and a revised registration).
- 2026-12-21 E90 fresh MMLU-Pro check run and written into Appendix K (pool cut from 12 to 9 models for compute time; regime-model H4 not run). The optional retitle is still undecided.
- 2026-12-21 E88 independent grouping returned and scored (200 items, 863 answers): human groups 39.5% plurality against exact 37.0% and oracle 44.0%, +2.5 points over exact with interval -0.5 to +6.0. One annotator, so no agreement figure. Written into Appendix K.
- 2026-12-21 E91 (confidence-aware pooling, primary linear pool +0.39 and +0.79 pp over plurality on P and S, below the strongest member on S) and E92 (accuracy-floored coverage, removes the coverage loss without a gain) run as remedies for the E90 and E82 negatives, written into Appendix K. Both chosen after E90 was known, so not independent confirmation. Frozen weighted log pool was degenerate with ten options.
