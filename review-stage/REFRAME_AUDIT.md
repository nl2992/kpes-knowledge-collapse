# Reframe claim audit

Date: 2026-12-09. Verdict: **FAIL — several reporting errors and scope overclaims; the central oracle/count arithmetic and E37 regime-specific outcome numbers are supported.**

## Scope and method

Audited `reports/reframe_claims.md` and `paper/main.tex`: abstract (28–36), Introduction contributions and consequence (53–59), last paragraph of “Aggregation and minority answers” (77), “Can suppressed answers be identified?” (191–214, including its table/caption), and Discussion (228–234). Repeated claims are mapped to all relevant locations below. The claims document's full numerical table is covered; older decomposition figures and external-paper statistics are explicitly distinguished from the identification/E37 evidence available in the requested source set.

Read all nine requested result files: `experiments/e31_pairs.npz`, `e31_diagnosis.json`, `e32_rc_include.json`, `e32_rc_blend.json`, `e36_baselines_include.json`, `e36_baselines_blend.json`, `e35_certify.json`, `e37_analysis.json`, and `e30_analysis.json`. Also read the corresponding analysis scripts, `e37_sample.py`, and `src/kpes/retention.py` to resolve metric definitions, feature counts, family labels and certification behavior. The E37 protocol was consulted for its declared design, not treated as proof of chronology or independence. No prior audit reports or executor result narratives were used as evidence. Only this report was written.

I independently decoded the NPZ archive and its NPY arrays, recomputed counts and AUROCs, and checked JSON arithmetic. A fresh zero-context reviewer independently checked the specified paper/result inputs; its numeric findings agreed. Review independence is same-family; acceptance is provisional. This is a source-to-claim audit, not a rerun of model inference or independent confirmation that the protocols were frozen before scoring.

Statuses: **verified** = matches the identified evidence at the stated precision and scope; **wrong** = numerical, labeling, population or configuration error, with correction; **overclaim** = conclusion exceeds available evidence. A row may verify its arithmetic while rejecting its interpretation.

## Required corrections

1. **Pooled micro and average-of-fold-micro results are mixed.** Pooled INCLUDE R3p is **+1.494382 pp**, while the unweighted outer-fold mean is **+1.57 pp**. INCLUDE RC-4 is **+1.404494 pp pooled**, versus **+1.46 pp fold mean**. E36's +1.30/+0.67 pp are explicitly fold means. E35's +1.44/+1.508 pp are means over 300 random splits. Label these separately; none of the latter summaries is “all test items pooled.”
2. **The “18-feature” second stage has 20 features**, and the dependence extension has 26. Correct the claims document and paper lines 196, 206 and 210.
3. **The boosted second-stage fold-mean AUROC rounds to .64, not .65** (paper line 206). Its exact mean is .64401479. The table's .62–.67 fold range also omits values that round to **.61**.
4. **AUROC is evaluated on all candidate pairs where correctness differs, not on actual deployed overrides** (caption line 210). The INCLUDE population is 4,327 recovery/destruction opportunities. For actual `dp>0` overrides, the score AUROC is .554928, not .648878.
5. **“All numbers in this section are micro ... on development data” is false** (line 194): line 214 is E37 held-out confirmation with macro-language accuracy. Restrict that sentence to the preceding development analysis and identify fold averaging.
6. **“Three unseen model families” is wrong under the repository's own family mapping** (abstract line 34, section line 214 and claims document E37 row). SmolLM2 and SmolLM3 both map to `smol`; granite and falcon are the two new families relative to the identification-development trio. Report three checkpoints new to that identification fit, including two new families, unless a different family taxonomy is defined and justified.
7. **“Certificate refused every threshold” overstates what the loop does** (line 214). It stops at the first failed test. “No threshold was certified” is supported; later thresholds need not have been tested.
8. **“No-harm guarantee ... makes overriding safe” is unsupported** (line 197). E35 implements a normal-approximation cluster-robust lower-bound heuristic on reused cross-fitted scores and reports zero observed negative gains across overlapping development splits. It does not establish a distribution-free or finite-sample safety guarantee, nor ensure future realized gain is nonnegative.
9. **The +0.9 [−0.2,+1.9] pp E37 pool is reproducible only as an approximate independence-based inverse-variance calculation.** The two regimes share the same items/languages, and the JSON supplies no covariance or paired pooled bootstrap. The interval is not validated for this dependent design.
10. **Remove categorical signal-exhaustion language** (“nothing we can observe”, “unless a new ... signal appears”). These experiments support modest discrimination and small observed gains for the tested implementations, not absence of useful information or necessity of new inference.

## Recomputed evidence ledger

Let `g = ok1 − ok0`, using the NPZ's named columns. Unanimous/no-alternative items are absent from its rows but included in the 8,900-item denominator.

| Quantity | Independently computed value |
|---|---:|
| NPZ shape / distinct item IDs | 6,546 × 28 / 6,546 |
| Recovery opportunities, `ok1 > ok0` | 1,807 |
| Destruction opportunities, `ok1 < ok0` | 2,520 |
| Neutral competing pairs | 2,219 |
| Pair oracle, `100 * sum(ok1 > ok0) / 8900` | +20.3033707865 pp |
| Always challenge, `100 * sum(g) / 8900` | −8.0112359551 pp |
| Actual `dp>0` overrides / recovery / destruction | 1,925 / 691 / 558 |
| Actual deployed net, `100 * (691 − 558) / 8900` | +1.4943820225 pp |
| All nonneutral pairs: score / logistic / boosting AUROC | .6488778208 / .6476537451 / .6428445156 |
| Actual `dp>0` nonneutral overrides: score / logistic / boosting AUROC | .5549279264 / .5354843897 / .5530956123 |
| E31 mean fold AUROC: score / logistic / boosting | .6504529311 / .6496539679 / .6440147897 |
| INCLUDE RC-2 pooled gain, `(636−513)/8900` | +1.3820224719 pp |
| INCLUDE RC-4 pooled gain, `(654−529)/8900` | +1.4044943820 pp |
| INCLUDE RC-5 pooled gain, `(853−766)/8900` | +0.9775280899 pp |
| BLEnD RC-2 pooled gain, `(143−125)/5081` | +0.3542609722 pp |
| BLEnD RC-4 pooled gain, `(139−122)/5081` | +0.3345798071 pp |
| BLEnD RC-5 pooled gain, `(244−239)/5081` | +0.0984058256 pp |

The last BLEnD example illustrates why the distinction matters: RC-5's reported fold mean is −0.01 pp while its pooled gain is +0.0984 pp. These are distinct estimands, not inconsistent counts.

## Claim-by-claim audit: claims document

Locations refer to the descriptive row/bullet in `reports/reframe_claims.md`.

| ID | Claim | Status and evidence / correction |
|---|---|---|
| R01 | Identification, rather than availability, is the bottleneck; “nothing observable at inference reliably separates” beneficial from harmful minority answers. | **overclaim.** Tested scores discriminate above chance (about .65 AUROC), and these implementations do not bound what other estimators can extract from the same observables. Use “the tested implementations achieved modest discrimination and small gains in these pools.” The explicit “not a proof that no gate can work” caveat is appropriate but does not resolve the categorical preceding wording. |
| R02 | Selection papers optimize availability and none separates unavailability from suppression. | **overclaim / unsupported by supplied evidence.** The requested result files do not establish exhaustive claims about other papers; abstract-only reading cannot establish absence throughout a paper. Qualify as what was identified in the reviewed abstracts. |
| R03 | CAAF / OW/ISP signal classes are tested; methods themselves are not evaluated. | **verified** for the non-evaluation disclosure (`e36_baselines.py` expressly identifies stand-ins). **overclaim** if “same signal classes” implies matched inputs: self-reported confidence differs from calibrated letter logits; pairwise error correlation and dissenter history do not constitute a faithful evaluation of higher-order OW/ISP statistics. |
| R04 | Kim 2607.20768: 9.95 / 4.68 / 0.61%; Kim 2610.18786 decomposition/omission. | **overclaim if presented as verified by this audit.** Neither paper is an input in the requested evidence set. The quoted external numbers and full-paper omission claims cannot be verified here; this is missing evidence, not a demonstrated numerical error. |
| R05 | E30 plurality approximately equals best single: +0.3 pp [−1.7,+1.7], macro. | **verified.** `e30_analysis.json.plurality_vs_best = [.0032,−.0169,.0168]`, i.e. +.32 [−1.69,+1.68] pp. Accuracies .4098 versus .4067 are separately rounded. |
| R06 | Suppression 63%, 58%, 39%; CulturalBench 56–82%, at k=8. | **wrong** for the CulturalBench k=8 scope if that heading applies to the whole row: paper line 222 assigns 56/77/82% to k=3/5/8; k=8 is 82%, not a 56–82% range. Other decomposition percentages are outside the requested identification/E37 source set and are not independently verified here. |
| R07 | 8,900 INCLUDE items, 30 languages, E24+E29+E30, fixed three members. | **verified.** E31 JSON `n_items=8900`, `n_languages=30`, `sources={e24:1600,e29:2500,e30:4800}`; analysis script `M3` fixes Qwen2.5-3B/Phi-4-mini/SmolLM3. |
| R08 | Competing candidate / recovery / destruction = 6,546 / 1,807 / 2,520. | **verified.** Independently recomputed from NPZ; also matches E31 pooled JSON fields. |
| R09 | Pair-oracle micro headroom +20.3 pp. | **verified.** +20.3033708 pp over all 8,900 items. This is oracle selection between plurality and the stacker's chosen challenger, not necessarily an oracle over every member answer. |
| R10 | Deployed recovered/destroyed/net = 691 / 558 / +1.49 pp; fold mean +1.57. | **verified.** The row correctly distinguishes pooled micro and fold mean. `e31_diagnosis.net_gain_mean.r3p=.0157`; NPZ pooled gain +1.494382. |
| R11 | Pooled AUROC .649 / .648 / .643. | **verified.** Exact NPZ recomputation shown above; rounded E31 JSON fields .6489/.6477/.6428. |
| R12 | Logistic second stage has 18 features. | **wrong → 20.** `e31_diagnose.py:60–61`, `FEAT=NAMES[3:-2]`: p0,p1,dp (3), support counts (2), probabilities (6), entropies (3), margins (3), competence (3). |
| R13 | RC-2/RC-4 INCLUDE AUROC .650–.650; BLEnD .644. | **verified as fold means.** E32 INCLUDE `.6499/.6503`; BLEnD `.6444/.6443`. These are `mean_over_outer_folds`, not pooled AUROCs. |
| R14 | RC-4 gains INCLUDE +1.46 / BLEnD +.33 pp “(m)”. | **wrong if m means the document's “all test items pooled.”** These are fold means. Pooled counts give +1.404494/+0.334580 pp. The BLEnD rounded value happens to agree. |
| R15 | BLEnD deployed R3p +.41 pp, 5,081 items, 16 countries. | **verified** for sample size/group count and **wrong** for its declared pooled aggregation: +.41 is `mean_over_outer_folds.R3p_dp>0 *100`. The JSON does not contain pooled R3p counts sufficient to certify +.41 as a pooled result. |
| R16 | Calibrated probability average +1.30 / +.67 pp, micro leave-groups-out. | **verified as mean fold-level micro gains**, `e36_baselines_*.json.micro_gain_over_plurality_pp_mean_over_5_folds.prob_avg`. **wrong** under “all test items pooled”; pooled values cannot be recovered from these rounded fold rates alone without fold sizes/predictions. |
| R17 | Certification fraction 97.7%; gains +1.44 versus +1.51 pp; zero violations in 300. | **verified with aggregation qualification.** E35 fraction .9766667 = 293/300; mean gains 1.44 and 1.508 pp, rounded 1.51; `violations...=0`, `reps=300`. Gains are means of split-specific item-level test gains. The zero violations are empirical, among certified policies, with fallback on seven splits; the splits overlap. |
| R18 | E37 U macro accuracies .3475/.3475/.3684, no threshold certified. | **verified.** `U.acc_macro.{plurality,kpes_rc,prob_avg}` and `U.certified_tau=null`. “Unseen families” label is **wrong** under `family_of`; see R22/P16. |
| R19 | E37 U probability-average gain +2.1 [+0.1,+3.1] pp. | **verified.** `U.prob_avg_vs_plurality=[.0209,.0011,.0306]`, i.e. +2.09 [.11,3.06] pp. |
| R20 | E37 S macro accuracies .4413/.4452/.4385. | **verified.** `S.acc_macro` fields. |
| R21 | E37 S KPES-RC +.4 [−.4,+.5]; probability average −.3 [−1.3,+1.6] pp. | **verified.** JSON differences `[.004,−.0041,.0048]` and `[−.0028,−.0128,.0161]`. Use these explicit contrast fields rather than subtracting already rounded accuracies; .4452−.4413=.0039 is a rounding artifact. |
| R22 | E37 U consists of three unseen model families. | **wrong.** U = granite/Falcon3/SmolLM2, S = Qwen/Phi/SmolLM3. `src/kpes/retention.py.family_of` maps both Smol checkpoints to `smol`. There are two newly introduced family labels and three checkpoints new to the identification trio. |
| R23 | E37 pooled +.9 [−.2,+1.9] pp via inverse variance. | **verified arithmetic; overclaim as a validated pooled CI.** Taking `SE=(upper−lower)/3.92` and independent inverse-variance weighting of the two JSON contrasts gives +.880653 [−.151559,+1.912866] pp. Shared items/languages make independence unestablished. Use a joint paired cluster bootstrap or include covariance. No pooled statistic is saved in E37 JSON. |
| R24 | E31/E32/E36/E35 are micro “all test items pooled”; E29/E30/E37 macro-language. | **wrong** for the blanket first statement: distinguish pooled counts, unweighted fold means and means across repeated splits. **verified** that E30/E37 contrast accuracies are macro-language, as their scripts call `e23.macro` with language groups. E29 is not independently verified from the requested E30/E37 files alone. |

## Claim-by-claim audit: requested paper passages

| ID | Location / claim | Status and evidence / correction |
|---|---|---|
| P01 | Abstract 32: 8,900 items, 30 languages, oracle gain 20 points. | **verified**, E31 metadata and NPZ oracle +20.30337 pp rounds to 20 whole points. Specify pair-oracle if readers might infer unrestricted access to every member candidate. |
| P02 | Abstract 33: “nothing we can observe at inference tells” recoveries from harmful overrides. | **overclaim.** AUROC .65 shows some discrimination; the tested learners provide no impossibility result for existing observables. Restrict to modest performance of tested implementations. |
| P03 | Abstract 33: AUROC about .65 on INCLUDE and BLEnD. | **verified** as an approximate summary: INCLUDE pooled score .648878; BLEnD fold-mean score .6505, dependence gate .6443. These are different aggregation summaries and should be identified in the body. |
| P04 | Abstract 33: stacker recovers 691, destroys 558, net 1.5 points. | **verified**, pooled INCLUDE +1.494382 pp. “Best stacker” is not a prospectively established ranking over all models/methods; name R3p and identify this as development evidence. |
| P05 | Abstract 33: probability average captures most of the gain. | **verified descriptively on the comparable fold-mean estimates**, INCLUDE 1.30/1.57 ≈83%; BLEnD .67 exceeds .41. This does not establish statistical equivalence/superiority. |
| P06 | Abstract 34: frozen confirmation, nine languages; U +2.1, S −.3 pp; criteria unmet. | **verified numerically/design-wise** from E37 JSON, sample script's nine-language list and declared protocol. JSON `all_criteria_met_both_regimes=false`. Chronological freezing/untouchedness is not independently established by saved metrics. “Three unseen model families” is **wrong** (R22). |
| P07 | Abstract 35 and Introduction 59: diversity does not buy usable knowledge “unless a new ... signal” identifies minorities. | **overclaim.** Existing signals already yield small observed gains; failure of the tested estimators does not establish that new signals are necessary. Extra verification is an untested research direction, correctly identified as untested, not a demonstrated requirement. |
| P08 | Introduction 55: “Availability is not the bottleneck.” | **overclaim if generalized across these pools.** The stated suppression shares 39–63% imply unavailability still contributes 37–61% of plurality error; the evidence shows both bottlenecks. The separate decomposition percentages cannot be independently certified from the requested identification files. |
| P09 | Introduction 56: 8,900; oracle 20 points; no tried signal better than about .65; realized gains 1–2; probability average gets most. | **verified with scope qualification** for INCLUDE's approximately 20.3 pp pair headroom and 1.3–1.57 pp method gains, and approximately .65 average discrimination. **wrong if 1–2 applies to BLEnD**, whose R3p/probability-average fold means are .41/.67 pp. Individual folds exceed .65, so the .65 comparison must refer to aggregate summaries. The explicit “we tried” is appropriately limited. |
| P10 | Introduction 56: confirmation on new languages/families misses criteria. | **verified** for failure and nine-language design; describe partial family novelty (two family labels), not an entirely unseen-family trio. |
| P11 | Related Work 77: abstract-only reading, no evaluation of published methods. | **verified disclosure.** E36 code explicitly says CAAF/OW/ISP were not reproduced and uses generic stand-ins. No sentence in this paragraph claims to have evaluated those methods themselves. |
| P12 | Related Work 77: stand-ins use “the same signal classes”; “these papers report final accuracy” and cannot show availability versus identification. | **overclaim / insufficient evidence** for equivalence or exhaustive statements about the papers. A fixed-member change in aggregation can itself isolate an identification effect while leaving availability fixed; final accuracy does not necessarily preclude that inference. State that final accuracy alone does not report the particular recovery/destruction decomposition. Calibrated logits are not self-reported confidence, and pairwise dependence does not cover all higher-order signals. |
| P13 | Section 194: fixed three members; 30 languages/8,900 items; 16 countries/5,081 items; nested group holdout. | **verified** from E31/E32 metadata and script `M3`/five outer, four inner folds. Model membership is fixed for the development comparison. E36 baselines use outer holdout and tune the weighting stand-in internally, not a universal identical nested procedure for every learner. |
| P14 | Section 194: “All numbers in this section are micro ... on development data.” | **wrong.** E37 at 214 is macro-language held-out confirmation. Development headlines include fold means and AUROC summaries, not uniformly pooled micro statistics. Write “Development accuracy gains below are [specified summaries]; E37 is reported separately in macro-language accuracy.” |
| P15 | Section 195: 6,546 candidate items, 1,807 recoveries, 2,520 destructions; oracle +20.3, always challenge −8.0 pp. | **verified**, independently recomputed; see ledger. |
| P16 | Section 196: R3p 691/558, net +1.5 INCLUDE / +.4 BLEnD. | **verified as rounded source summaries**, but **wrong** to imply common pooled aggregation. INCLUDE comes from pooled counts; BLEnD .41 is an outer-fold mean. Label both or recompute a consistent pooled comparison. |
| P17 | Section 196: 18-feature second stage, separate recovery/destruction and dependence; AUROC .64–.65. | **wrong feature count → 20 base / 26 extended**. **verified** approximate AUROC of the reported overall summaries; R3p score, E31 gates and E32 RC summaries support .64–.65. These features are not an exhaustive test of dependence information. |
| P18 | Section 196: gating +1.4 against +1.6 INCLUDE; +.3 against +.4 BLEnD. | **verified only with explicit gate and aggregation mapping.** INCLUDE +1.4 can denote E31 logistic fold mean 1.38, E32 RC-2 fold mean 1.43, or RC-4 pooled 1.40449; they are not interchangeable. R3p +1.6 denotes fold mean 1.57, not pooled 1.49438. If referring to dependence RC-4, compare **1.46 versus 1.57 fold-mean pp** (1.5 versus 1.6 at one decimal), or **1.40449 versus 1.49438 pooled pp** (1.4 versus 1.5). BLEnD RC-4/R3p fold means .33/.41 do round to .3/.4. |
| P19 | Section 196: probability average +1.3 / +.7; stacker adds at most .3 pp. | **verified on the E36 common fold-mean metric**: INCLUDE 1.57−1.30=.27 pp; BLEnD .41−.67=−.26 pp. Interpret as observed average differences in these two development pools, not an upper bound on future gains. |
| P20 | Section 197: certification costs about .1 points. | **verified** as an empirical difference of mean split gains: 1.508−1.44=.068 pp, rounds to .1. |
| P21 | Section 197: “gives a no-harm guarantee ... makes overriding safe.” | **overclaim.** E35 JSON records development outcomes, not a theorem. Script uses estimated cluster variance and the asymptotic normal multiplier 1.645. Repeated evaluation splits reuse OOF scores fitted across the pooled language collection; calibration and evaluation are not a fresh, independently trained certification experiment. Fixed-sequence ordering does not by itself validate its individual approximate tests or guarantee future realized outcomes. Replace with the empirical R17 result and state the approximate inference assumptions. |
| P22 | Table 205: stacker score .65 / .65. | **verified as fold means**, E32 `.6505/.6505`; E31 INCLUDE exact fold mean .6504529. |
| P23 | Table 206: logistic / boosted .65 / .65. | **wrong → .65 / .64.** Means of E31 fold AUROCs are .6496539679 and .6440147897, respectively. Even pooled boosting .6428445 also rounds to .64. |
| P24 | Table 206 and caption 210: 18-feature stage, INCLUDE only. | **wrong → 20 features**; **verified** that the E31 single-classifier LR/boosted second-stage experiment was run on INCLUDE only. E32 separately runs recovery/destruction estimators on both datasets. |
| P25 | Table 207: separate recovery/destruction with dependence .65 / .64. | **verified**, E32 RC-4 fold means `.6503/.6443`. |
| P26 | Caption 210: five held-out language/country folds. | **verified**, E31/E32 five outer-fold outputs. These are fold-mean AUROCs, not a pooled micro accuracy statistic. |
| P27 | Caption 210: AUROC “among overridden items.” | **wrong population.** Scripts restrict to `ok1−ok0 != 0`, regardless of deployment decision. There are 1,807+2,520=4,327 such INCLUDE candidate pairs. Actual `dp>0` recovery/destruction overrides number 691+558=1,249 and yield score AUROC .554928. Use “among competing-answer pairs for which exactly one of plurality and challenger is correct.” |
| P28 | Caption 210: single folds .62–.67. | **wrong → .61–.67** for the displayed methods. E31 boosting minimum .6145762, BLEnD RC-4 minimum .6129; both round to .61. If the unshown RC-5 is included, its BLEnD minimum .6017 requires .60. |
| P29 | Caption 210: pooled INCLUDE .649 / .648 / .643. | **verified**; see NPZ recomputation. These pooled values differ appropriately from the table's fold means. |
| P30 | Section 214: nine unseen languages, 1,789 test items, macro-language, two regimes with three members each. | **verified as documented sample design and saved sample size**, `e37_sample.py.LANGS`, E37 `U/S.n_test=1789`, scripts' macro calculation and member lists. Independent raw-sample checks for language nonoverlap and historical untouchedness were not performed; protocol assertions do not prove these. |
| P31 | Section 214: three unseen families granite/Falcon3/SmolLM2, versus three seen families. | **wrong unseen-family count**, R22. S does have three seen family labels (`qwen/phi/smol`). |
| P32 | Section 214: “certificate refused every threshold,” equalled plurality .348. | **overclaim** for “every threshold”: `e37_analysis.py:43–46` stops at the first failure; later thresholds may never be checked. **verified** no threshold certified (`null`), zero overrides/recovered/destroyed and identical macro accuracies .3475, rounding to .348. |
| P33 | Section 214: S KPES-RC +.4 [−.4,+.5] pp. | **verified**, E37 contrast +.40 [−.41,+.48] pp. |
| P34 | Section 214: U probability average +2.1 [+.1,+3.1]; S −.3 [−1.3,+1.6] pp. | **verified**, exact values R19/R21. |
| P35 | Section 214: confirmation criteria not met. | **verified.** Both regimes fail the three gain/suppression criteria and pass lower-quartile noninferiority; `all_criteria_met_both_regimes=false`. Failure is not evidence of zero benefit. |
| P36 | Section 214: results limited to small open models/tested signals, do not show no gate can work. | **verified and appropriately qualified.** Keep this qualification consistent with abstract/Introduction/Discussion. |
| P37 | Discussion 231: AUROC about .65, 20-point headroom, realized gains one to two points. | **verified for INCLUDE** as approximate point summaries. **wrong if read as covering BLEnD**, whose reported gains are below one point. Specify INCLUDE and development status. |
| P38 | Discussion 231: “a gap in what the existing signals carry,” rather than any particular method. | **overclaim.** Testing a finite collection of estimators does not determine the information content or best achievable discrimination of their inputs. Say “a gap between oracle headroom and the gains of our tested estimators.” The following caveat about untested signals does not address untested uses of existing signals. |
| P39 | Discussion 231: extra inference is the “most plausible” route and “we did not run” option permutation / verification. | **overclaim** for comparative plausibility: these results do not rank research directions. Candidate verification was not tested in the identification study. If “option permutation ... we did not run” is read study-wide, it is **wrong**: paper appendix lines 271/283–287 describes permutation/rotation experiments. Say no candidate-specific verification or permutation-based gate was evaluated in this identification experiment. |
| P40 | Limitations 233: “The one prospectively frozen method we tried ... did not beat plurality on a held-out multilingual benchmark.” | **overclaim / misleading scope.** Initial held-out test results are outside the requested E31–E37/E30 evidence; the paper also describes multiple frozen evaluations, and E37 S has a positive point estimate with an interval crossing zero. Use “did not meet its prespecified success criteria” and identify which evaluation. Do not collapse absence of a statistically established gain into a nonpositive point estimate. |

## E37 pooling and certification interpretation

The E37 per-regime results are reported correctly at the quoted precision. The family label, threshold-search description and pooled uncertainty need correction. The approximate inverse-variance reproduction is:

`se_U = (.0306 − .0011)/3.92`, `se_S = (.0161 − (−.0128))/3.92`, `w_r = 1/se_r^2`;

`mu = (w_U*.0209 + w_S*(−.0028))/(w_U+w_S) = .0088065325`;

`mu ± 1.96/sqrt(w_U+w_S) = [−.0015155920, .0191286571]`.

This calculation ignores covariance between model-regime contrasts on identical test items. The supplied marginal intervals do not determine that covariance. A valid replacement should resample the same language/subject clusters jointly across both regimes, define the regime weights in advance, and recompute the pooled contrast for each replicate. Until then, call this a descriptive approximate derivation and avoid treating its interval as confirmatory evidence.

For certification, E35 supports exactly this empirical statement: “Across 300 overlapping development language splits, a threshold was certified in 293, mean test gain was +1.44 pp versus +1.508 pp without certification, and no certified split had negative observed test gain.” It does not support unconditional “safe” or “no-harm guarantee” language. E37 U's fallback establishes that this run's procedure certified nothing, not that every threshold was harmful or could never certify.

## Recommended replacement for the core inference

“In a fixed three-member ensemble on INCLUDE development data, an oracle choosing between plurality and the stacker's competing answer could gain 20.3 percentage points. Our tested inference-time scores achieved about .65 recovery-versus-destruction AUROC, while deployed R3p recovered 691 errors and destroyed 558 correct answers, for a pooled micro gain of 1.49 points. Calibrated probability averaging captured most of the gain under the comparable fold-mean metric. These experiments leave open whether other estimators using the same inputs, or additional verification signals, can recover more. E37 did not meet its prespecified success criteria; its regime-specific macro-language results are reported separately.”

No manuscript, results, scripts or claims document were edited.
