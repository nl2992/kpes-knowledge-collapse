**Verdict: revisions required.** The 62% diagnostic is supported, but the disclosures, leakage test and future protocols need fixes. Ranked by priority:

1. **Repair the code-execution design before running it.** [future_designs.md:19](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/future_designs.md:19) groups programs by pass/fail vectors. Different incorrect outputs can share the same vector, creating artificial consensus. Group by actual output vectors on fixed inputs; use pass/fail separately for correctness. The existing code audit also says hidden tests are unavailable, so specify obtainable visible tests and label the result a proxy. Evaluate all code questions to measure the net change, rather than only existing suppression cases. Preserve container-only execution, with no host credentials, Docker socket or writable host mounts.

2. **Qualify the Kim sentence; keep the estimate.** [main.tex:41](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:41) should say:
   > “Among jointly wrong, parseable answers, pooled pairwise agreement is 61.9% (95% CI [61.3, 62.5]), versus 33.3% for independent uniform choices among the three wrong options.”

   E17 correctly excludes invalid answers from both numerator and denominator. A read-only cache calculation reproduces **3,895,465 / 6,294,120 = 0.6189054**. There are 6,411 invalid responses, so the qualification matters. The conditional uniform reference is correct for four-option MMLU; it is not an empirical independence baseline preserving models’ answer preferences. [HELM’s methodology](https://crfm.stanford.edu/2024/05/01/helm-mmlu.html) confirms generated A–D answers.

3. **Correct the Ethics and Limitations disclosures.** [main.tex:226](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:226) and [main.tex:229](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:229):
   - Replace “no human annotation” with **“no new human annotation”**; BLEnD supplies human annotations.
   - Attribute country labels to benchmarks and regional groupings to this study’s mapping.
   - Include **CulturalBench local inference and permutation runs** in GPU use; “CPU analysis otherwise” is inaccurate.
   - Separate **5,081 BLEnD items, five models, three families** from **CulturalBench’s four models from one provider**.
   - State that D1 affects E12 BLEnD scoring as well as E14, as the deviation report records.
   - Provider-terms compliance remains unverified by the inspected evidence.

   The question count and CulturalBench provider concentration are supported; the 8 GB GPU description is consistent with repository documentation.

4. **Fix the retention-aware aggregator’s calibration plan.** [future_designs.md:14](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/future_designs.md:14) incorrectly describes E14 reliability as available for a held-out half: E14 uses 640 sampled **test** items. Exact template families held out at evaluation have no corresponding calibration reliability estimates. Define transferable features or a fallback, obtain reliability labels on calibration items, and freeze an untouched evaluation set. Demonstrating “no loss beyond one point” also requires an interval criterion, not merely a point estimate.

5. **Resolve E16’s generation and budget contradictions.** [future_designs.md:6](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/future_designs.md:6) specifies greedy generation, while the next line specifies temperature-0.7 sampling. Choose one; different seeds do not create independent greedy runs. Freeze country/language counts—the stated 40 items per country does not explain approximately 500 per language—and check truncation and answer matching before committing to 45,000 generations.

6. **Replace the purported selector-leakage test.** [test_wp5_group_calibration_tokens.py:39](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/tests/test_wp5_group_calibration_tokens.py:39) never calls a selector. It only confirms that changing excluded rows leaves a calibration slice unchanged. Exercise the actual selection/fitting path using models with different calibration/test rankings, then perturb test outcomes and verify unchanged fitted choices. The split, empty-group and plurality tests check real behavior. The tokenizer test is useful but covers one tokenizer and a short prefix, rather than the rendered scoring prompts.

7. **Keep novelty verification explicitly provisional.** [novelty_matrix.md:16](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/novelty_matrix.md:16) appropriately limits its negative finding to abstracts; it does not establish full-text novelty. Scope the opening coverage-versus-voting claim to HELM. Remove the stale Liu bibliography-title warning—the current bibliography matches the [indexed title](https://arxiv.org/abs/2604.17139). The *Wisdom of LLM Crowds* weighting claim is supported in [§3.4](https://arxiv.org/html/2607.18269v2), rather than its abstract; update the verification label accordingly. Keep unresolved venues and “Ram 2026” unresolved.

No files were changed. Python test execution was blocked by Windows process permissions; numerical cache verification succeeded separately. The independent Kim/test review was same-family, so acceptance remains provisional.