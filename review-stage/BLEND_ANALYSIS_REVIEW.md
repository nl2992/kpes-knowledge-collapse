# Codex gpt-6.1 (medium) review of the BLEnD analysis script and pool change, 2026-12-03

Brief: review-stage/BLEND_ANALYSIS_REQUEST.md. Verbatim output:

**Verdict: sound with fixes.** The primary test contrast is implemented sensibly, but several secondary analyses are incorrect or incomplete. Fix these before test scoring.

I read all six referenced files, inspected the calibration JSONs and metadata, and independently recomputed calibration selectors from the logits. The response directories contain calibration files only. No files were modified. Python execution was unavailable, so the independent calculations used JavaScript; I did not rerun the complete analysis script.

**Ranked findings and minimal fixes**

1. **The mechanism analysis can report the wrong winning answer.**  
   [`mechanism()`](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e12_blend_analysis.py:186) resolves vote ties toward the lowest letter. Actual plurality resolves them using calibration model accuracy. Consequently, the mechanism can attribute suppression to an option that did not win—even the gold option.

   This is observable in the cached data: for the full-calibration greedy set, 44 of 261 suppressed items have different reconstructed and actual winners; 17 reconstructed “winners” are gold.

   It also drops dummy-winning items from both observed and expected US/UK shares, contrary to the requirement to use the same suppressed items, and omits reporting by gold-letter position.

   **Minimal fix:** retain the actual plurality predictions; use those for attribution. Count dummy winners separately while retaining them in the prescribed share denominator, with observed US/UK indicator zero. Compute the expected fraction over all three wrong options on those same items. Add gold-position strata and specify handling of countries with no suppressed items.

2. **Dry-run diagnostics mix different fitted ensembles; repeatability has a separate exclusion-indexing bug.**  
   In the [calibration driver](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e12_blend_analysis.py:277), correctness vectors combine both held-out folds, but `info` and `rules` come from the last fold. `summarise()` then computes repeatability and mechanism using that last fold’s members over all calibration items. Those diagnostics do not describe the combined held-out predictions. Keys absent in one fold can also retain zero-filled observations.

   Separately, [`repeatability()`](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e12_blend_analysis.py:211) indexes `man.p_correct`, which retains original model columns, using indices from the restricted benchmark. Excluding a model can silently assign another model’s probabilities. Current full-calibration data exclude nobody, so that particular bug is dormant.

   **Minimal fix:** compute diagnostic records within each fold and combine aligned per-item records; retain fold-specific membership and aggregator choices. Restrict probability columns alongside the benchmark, or index probabilities by original model name. Treat unavailable fold analyses explicitly rather than filling them with failures.

3. **Alternative-variant evaluation does not implement Addendum 1 item 2.**  
   The [test branch](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e12_blend_analysis.py:287) evaluates primary and alternative variants separately. Primary uses 3,489 test items; alternative uses 3,318. There is no primary evaluation restricted to those same 3,318 items, and no unchanged-gold-text subset. Loading `gold_text` does not implement that comparison.

   Fitting on primary calibration data is correct.

   **Minimal fix:** align variants by manifest `item_id`, evaluate both on identical eligible items, and repeat on the unchanged-gold-text subset. Reuse the primary-calibration fits and shared template bootstrap weights. Reserve the primary success label for the designated primary analysis.

4. **Required recovery and weakest-country outputs are missing.**  
   [`summarise()`](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e12_blend_analysis.py:249) reports marginal macro intervals for aggregators, but omits:

   - Paired recovery contrasts against plurality and the calibration-best single.
   - Worst/lower-quartile outcomes for recovery methods.
   - The common calibration-defined lowest-four-country analysis.
   - Decomposition for aggregators other than plurality, and suppression share of error.

   Recording `selected_aggregator` alone does not provide the selected policy’s paired recovery analysis, especially when choices differ across dry-run folds.

   **Minimal fix:** retain a selected-aggregator correctness vector and calculate these outputs using the existing shared `Boot` instance. Keep marginal aggregator results secondary; do not choose among them using test performance.

5. **Addendum 2’s k = 2 and 4 replications are absent.**  
   [`run_pass()`](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e12_blend_analysis.py:119) constructs only `{primary_k, 3}`. With five models, that is just k = 3.

   **Minimal fix:** add k = 2 and 4 as secondary replications, retaining k = 3 as the sole primary.

6. **Name-based tie rules are not fully implemented.**  
   In [`baselines.py`](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/src/kpes/select/baselines.py:16), accuracy ties inherit input order. `_argbest()` does likewise after accuracy ties; plurality inherits member order for tied model accuracies. Matching compares model lists in their input order rather than canonical lexicographic order.

   **Minimal fix:** explicitly use accuracy followed by model name, and compare sorted name lists for matching ties. This is a reproducibility defect, not evidence that the current full-calibration selection is wrong.

7. **The scorer’s “context” token check does not check context.**  
   [`e12_blend_score.py`](/C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e12_blend_score.py:76) checks bare-letter encodings, then records `letter_ctx_single_token`. It never verifies tokenization after the rendered `"Answer: "` prefix and does not assert success.

   **Minimal fix:** validate the actual rendered prefix and letter continuation before test scoring. The existing metadata’s `true` values do not establish that contextual check. This does **not** establish that the cached logits are wrong.

**Addendum 1 items 1–6**

| Item | Assessment |
|---|---|
| 1. Matching | Micro-accuracy, thresholds, largest subset and matched k = 3 are correct. Canonical lexicographic tie handling needs fixing. |
| 2. Variants | Primary-calibration fitting is correct; paired eligible-item and unchanged-gold analyses are missing. |
| 3. Mechanism | Incorrect winner reconstruction, altered denominator through dummy exclusion, missing gold-position reporting. |
| 4. Interpretation | Primary numerical thresholds are correct. “No voting cost”/unresolved classification is absent; alternative output should not receive a primary success label. |
| 5. Fixed choices | Micro selectors, fixed hyperparameters and grouped aggregator CV are implemented. Name ties and common weakest-country outputs are incomplete. |
| 6. Bootstrap | Correct for the implemented primary contrasts: shared template weights, recomputed country denominators, equal-country macro averaging, conditional on calibration fits. |

Addendum 1 item 8’s **high-confidence singleton-correct definition is otherwise implemented correctly**: exactly one argmax-correct member, its restricted probability ≥ .8, and all others ≤ .2. These remain descriptive letter-probability diagnostics.

**What the five-model pool means**

All five pass exclusion. Calibration accuracies range from **52.32% to 59.48%**, a **7.16-point spread**, across three families. Therefore the matched pool correctly equals the whole pool.

That preserves the primary contrast and satisfies the operational matching rule. It provides **one capability-bounded analysis**, however; the matched result is an exact duplicate, not additional corroboration from a restricted pool. The family-aware k = 3 comparison is likewise structurally identical because it selects all three family representatives.

My independent full-calibration calculation gives:

| Selector | Selected models | Micro coverage |
|---|---|---:|
| Top-k | Qwen2.5-3B, Qwen3-1.7B, SmolLM3 | 76.88% |
| Greedy coverage | Qwen2.5-3B, Phi-4-mini, SmolLM3 | 77.45% |
| Pairwise diversity | Qwen2.5-1.5B, Phi-4-mini, SmolLM3 | 76.88% |

Thus greedy/pairwise equality in the dry run is **not forced by the implementation or pool**. The full-calibration selectors differ. Greedy’s calibration advantage over top-k is only **0.57 points micro**, or **0.51 points macro**. A negative held-out dry-run coverage difference is compatible with selection variability and the intentional micro/macro mismatch. Greedy also need not find the globally best subset.

The dry run is neither evidence for the reversal nor evidence against it.

**What is correct**

- Main-path kept/family/matched benchmark index remapping is correct; the probability indexing exception is described above.
- Worst-country and lower-quartile deltas correctly calculate **difference of each method’s statistics**, including reselecting each method’s lowest countries within bootstrap replicates.
- The primary paired bootstrap and conjunctive success thresholds are correct.
- Selection and fitting do not access test outcomes. Aggregator CV holds templates out for aggregator fitting. Because members are selected using all calibration labels, its scores are conditional selection scores—not an unbiased nested estimate of the complete pipeline. That does not contaminate the held-out test evaluation.
- Candidate restriction is asserted for every evaluated aggregator.

Before test scoring, a **dated 2026-12-03 addendum** should record these implementation repairs and pin the remaining choices: the metric defining the common lowest four countries, mechanism weighting and empty-stratum handling, aggregator candidate/tie order and conditional-CV interpretation, paired variant cohorts, and secondary k = 2/4 reporting. State explicitly that matched/full results coincide and the family comparison is degenerate. None requires changing the manifest, expanding the pool, or relaxing the primary thresholds.