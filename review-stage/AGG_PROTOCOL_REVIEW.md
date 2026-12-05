**Verdict: revise before freezing.** The main blocker is that the family cap makes the top-k aggregator ignore learned reliability.

1. **Remove the family cap from the primary comparison.** Top-k contains two Qwens and SmolLM3. The 50% family cap forces SmolLM3 to receive exactly half the weight. Its highest calibration accuracy then wins every tie, so the aggregator always returns SmolLM3’s answer. Match constraints between reliability and competence weighting to isolate the reliability contribution. See [aggregator definition](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/retention_aggregator_protocol.md:13).

2. **Clarify the sampling cap.** Calibration has 98 templates: a global maximum of three items per template permits only 294 items. Specify “three per template **within each country**,” consistent with E14, and freeze country quotas totaling 600 and the sampled IDs.

3. **Correct “untouched evaluation set.”** I verified **1,592 calibration items, 3,489 test items, zero shared templates**, and all 640 E14 items inside test. Calibration-only fitting avoids direct test-label leakage, but test outcomes have already been examined. Describe this as a frozen follow-up on a previously analyzed benchmark, not independent confirmation.

4. **Test-time features are available; freeze their construction.** Use cached P0/r0 logits, define margin as the largest minus second-largest restricted A–D softmax probability, and compute agreement using only the current three members. Keep accuracy tables, fitting, regularization, and baseline selection calibration-only. Any tuning should use template-grouped calibration folds.

5. **The recovery contrast is valid with a common denominator.** Both methods must use the identical plurality-defined suppression set. Freeze country support, zero-denominator handling, and shared template bootstrap weights. Call it *suppressed-item recovery*, rather than recovery of all plurality errors. Specify safety accuracy’s averaging and interval; require both gates. Success would not establish higher overall accuracy than competence weighting.

6. **Resolve multiplicity.** Designate one ensemble as primary and the other secondary, or explicitly adjust multiple primary claims. Define the 97.5% two-sided percentile interval as endpoints **1.25/98.75**.

7. **The 36,000 budget is consistent only with cached evaluation.** `600 × 12 × 5 = 36,000` covers label collection. State that evaluation requires no additional model calls. “Equal cost” means equal ensemble inference cost, excluding the additional training cost; best-single is a cheaper reference.

8. **Inherit the actual scoring convention explicitly.** E14 records contextual tokenization mismatches rather than aborting on them. Carry forward that disclosed limitation from [D1](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/protocol_deviations.md:2). Interpret the target as repeatable answer production, and the margin as a predictor—not calibrated confidence or proof of knowledge.

No files changed or models run. The fresh reviewer corroborated these findings; review independence is same-family and acceptance remains provisional.