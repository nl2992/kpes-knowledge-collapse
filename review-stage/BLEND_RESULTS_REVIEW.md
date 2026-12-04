**Verdict: sound with fixes.** The quoted numbers match the JSON after rounding. Both preregistered primary conditions fail; the accuracy interval satisfies the preregistered ±2-point equivalence criterion.

Ranked findings and minimal fixes:

1. **Scoping language is too strong.** [Paper lines 230/235](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:230) and [report line 25](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/blend_results.md:25) imply absence or confinement to HELM. Addendum 2 says the reduced-pool null is unresolved. Replace with: “The preregistered reversal criterion was not met in this five-model pool; accuracy was equivalent within ±2 points.” Capability spread explaining the difference remains unresolved.

2. **“No aggregator beats plurality” is literally false.** [Report line 22](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/blend_results.md:22): on greedy coverage, country competence scores .628300 versus plurality .626378, a **+0.192-point** difference. Replace with: “The calibration-selected aggregator was plurality and therefore added no gain over plurality.” Statistical superiority requires a paired contrast.

3. **Label the lower-quartile result secondary.** [Paper line 230](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:230) highlights +3.0 [0.8, 5.2] without that qualification. Write: “In a secondary descriptive analysis, lower-quartile coverage increased by 3.0 points [0.8, 5.2].” Mark nonmacro report-table rows secondary. This result cannot rescue primary failure.

4. **Identify the ensemble behind ancillary statistics.** The 15.9% suppression, 555 suppressed items, 24.4% versus 18.4% US/UK shares, and +2.8-point single-model comparison concern **top-k at k=3**. Introduce that passage with this qualifier; greedy has different suppression statistics.

5. **Remove the alternative-set pass/fail statement.** [Report line 19](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/blend_results.md:19) says “success rule not met,” whereas Addendum 3 specifies sensitivity reporting without a primary-success label. Retain the estimates and equivalence statement. The paired eligible-item and unchanged-gold analyses are present in the JSON.

6. **Carry preregistered limitations into the paper.** [Limitations line 236](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:236) should mention possible contamination and that template holdout permits overlapping cultural topics. Small-pool and degenerate-check limitations are already disclosed.

Rubric assessment: novelty framing is acceptable as an empirical confirmation attempt; evidence-to-claim fit needs the qualifications above. Reproducibility has substantial support from scripts, manifests, and saved logits: **all ten test-logit hashes match**. I did not rerun the full analysis.

No files changed.