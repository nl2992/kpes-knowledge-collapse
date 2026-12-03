# Codex gpt-6.1 (medium) review of the BLEnD preregistration, 2026-12-03

Brief: review-stage/BLEND_PREREG_REQUEST.md. Reviewer read-only; no files modified. Verbatim output follows.
**Verdict: sound with fixes.** The primary comparison is defensible, but several analysis rules and interpretations need dated addenda before inference.

I read every listed file, checked both source-file hashes and the manifest hash, and independently reconstructed the primary and alternative variant choices from all 305,939 source rows: **zero selection mismatches**. The manifest contains 5,081 items, with 98 calibration and 198 test templates and no template crossing the split. I modified no files and ran no inference.

Ranked findings, with minimal fixes:

1. **The capability-matching rule can produce a pool on which the primary comparison is impossible or trivial.**  
   The [preregistration](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/blend_preregistration.md:74) permits four matched models, but the primary ensemble has five members. With exactly five eligible models, both selectors necessarily choose the entire pool. Exclusions can create the same problem. The largest qualifying subset also lacks a tie-breaker.

   **Minimal fix:** retain the ten-point spread and three-family requirement; fix **k = 3 for the matched-pool analysis**, provided at least four models qualify. Specify deterministic subset ties and what happens when exclusions or loading failures reduce the main pool. Do not choose a replacement primary k after inspecting effects. Feasibility cannot be predicted reliably without calibration results; “infeasible” is an appropriate outcome. Calibration matching is an operational capability control, not proof of equal underlying capability.

2. **The alternative variants do not isolate distractor sensitivity.**  
   The alternative changes the **gold answer text in 89 items**, including **52 test items**. For example, `Al-en-40|Algeria` changes from “sablettes park” to “botanical garden hamma.” Thus the statement that variants differ only in distractor sets is incorrect. Also, 171 test items have no alternative.

   **Minimal fix:** preserve the frozen manifest and call this **variant sensitivity**. Compare primary and alternative results on the same eligible items, with frozen selectors, ensemble membership and fitted aggregators. Report a further comparison restricted to unchanged gold text. Otherwise differences mix presentation, answer choice, sample composition and potentially refitting.

3. **“Whose answer won” currently overstates what the metadata identifies.**  
   There are **878 test items with dummy distractors**; a wrong winner therefore need not have a source culture. Moreover, `choice_countries` records construction provenance, not exclusive cultural ownership of an answer. The proposed “expected share” is unspecified.

   Position also matters: **all 5,081 primary option lists are alphabetically sorted**. US/UK wrong options occupy A 652 times but D only 320 times in test. Balanced gold letters do not remove this association between provenance and position.

   **Minimal fix:** report dummy winners separately. Define an item-specific exposure baseline on the **same suppressed items**, using the same macro-country weighting as the observed statistic. For example, compare the US/UK winner indicator against the fraction of that item’s three distractors tagged US/UK. Describe this as a uniform-distractor benchmark, and report position-stratified results. Without an option-order control, restrict the conclusion to **overrepresentation of US/UK-tagged distractor content under this presentation**, rather than establishing cultural homogenisation.

4. **The decision tree licenses conclusions stronger than the tests support.**  
   [Section 9](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/blend_preregistration.md:92) calls a successful full-pool contrast “capability-comparable,” even if matching fails. A point estimate within ±1 point does not establish negligible voting cost; failure to meet either success criterion does not establish absence of the trade-off.

   **Minimal fix:** separate full-pool replication from matched-pool evidence. Require an interval wholly within a declared equivalence margin before claiming negligible cost; otherwise say unresolved. Describe macro-country success as an **average-country analogue** of the MMLU reversal: it does not itself replicate the worst-subject coverage headline.

5. **Several consequential analysis choices remain unspecified.**  
   Variant choice and split seed are **already fixed** and should remain fixed. However, “calibration accuracy,” selector objectives, aggregator selection and robustness details still admit choices. The existing selector implementation uses **micro-average accuracy and coverage**, whereas the primary evaluation is macro-country. That mismatch is permissible if intentional, but needs declaration.

   **Minimal fix:** before calibration, specify:

   - Micro versus macro calibration accuracy for exclusions, ranking and matching.
   - Greedy coverage’s calibration objective.
   - Selector, subset, model-rank and plurality tie-breaking, including final exact ties.
   - Fixed aggregator parameters—existing values include γ = 5, τ = 20 and stacker L2 = 1—and the rule for choosing among aggregators. Any internal validation must split by template.
   - The family mapping, representative-selection rule and robustness k.
   - Whether weakest-country statistics independently reorder countries for each method or evaluate a common designated set.

   Freeze the resulting implementation before test scoring, as planned.

6. **Template splitting prevents direct template reuse, but does not establish semantic independence.**  
   I found **no exact normalised stem duplicates across the split**. Related questions do cross it: calibration asks which sports women watch (`Jod-ch-37`), while test asks which sports women play (`Gu-ch-09`) and which sports men watch (`Jod-ch-38`). I also found **351 distinct option strings shared across calibration and test**.

   **Minimal fix:** keep the split. State that generalisation is to held-out template IDs within overlapping cultural topics, not wholly novel semantic domains. Reused distractor strings are not automatically leakage: they are not provided as labelled calibration examples to the individual models during inference. If broader semantic independence is claimed, add an outcome-blind grouping of related templates and a corresponding sensitivity analysis; do not reshuffle to obtain a preferred result.

7. **The scorer does not record the promised protocol provenance, and tokenisation needs checking before use.**  
   In [the scorer](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e12_blend_score.py:56), model and tokenizer revisions are not supplied explicitly. The sidecar records neither resolved revisions nor the chat template; the variable `rev` is unused. Letter IDs come from the **last token** of an isolated encoding, without verifying that each letter is one token or checking its behaviour after the actual prefix.

   **Minimal fix:** record the resolved model/tokenizer revisions and actual rendered template, and use the same revisions for calibration and test. Before scoring, inspect each tokenizer’s A–D encodings and rendered assistant prefix, including thinking-mode handling. This is a required implementation check, not evidence that the current token IDs are wrong.

8. **The “repeatability” analysis measures restricted letter confidence, not empirical stability.**  
   [Section 8](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/blend_preregistration.md:86) correctly computes the probability under sampling restricted to those four token logits. It does not establish repeatability across prompts, option orders or unrestricted generations. Deterministic argmax predictions themselves do not vary across such hypothetical restricted samples.

   **Minimal fix:** rename these quantities **restricted letter probabilities** and **high-confidence singleton-correct items**. Keep the fixed thresholds as descriptive diagnostics. Contamination likewise limits interpretation as novel knowledge, but does not invalidate the measured coverage–aggregation contrast on this benchmark.

9. **The primary inference rule is basically correct; clarify its inferential scope.**  
   Equal-country macro averages are sensible for this question. Shared template-level Poisson weights preserve paired comparisons and cross-country dependence within a template. Requiring **both** directional endpoints is an intersection–union decision; a Bonferroni adjustment is not necessary for that single conjunction.

   **Minimal fix:** recompute each country’s weighted denominator inside every bootstrap replicate, then average the 16 country rates equally. State that intervals condition on the calibration-fitted selectors and models. The current rule demonstrates supported **directions plus practical-sized point estimates**; it does not establish that the population effects exceed +3 and −1 points. Secondary intervals remain pointwise, and k = 3 should not become a second route to primary success.

The frozen manifest is usable. These fixes can be recorded as dated addenda, preserving its items, seed and primary variants.
