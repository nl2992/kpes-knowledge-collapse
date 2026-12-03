# BLEnD confirmation study: preregistration (draft for approval)

Status: design only. No model has been run on BLEnD. Everything below is frozen when this file, `experiments/e12_blend_manifest.py`, `experiments/blend/manifest.csv` and `experiments/blend/input_hashes.json` are committed together, before any inference. Thresholds are proposed research decisions, not standards.

## 1. Question and claims being tested

On a population the project has not analysed before, with a capability-comparable pool and one common protocol:

1. **Reversal.** Does coverage-oriented selection raise oracle coverage while lowering plurality accuracy relative to top-k accuracy selection?
2. **Capability.** Does the reversal survive in a calibration-matched subset?
3. **Recovery.** Can a calibration-selected aggregator recover the added availability, and does it beat the calibration-selected best single model?
4. **Groups.** Does overall recovery hide losses in the weakest countries?

Honest negative outcomes are possible for each; section 9 says what each would mean.

## 2. Where the data differs from the proposed spec

| Proposed | What the files contain | Decision |
|---|---|---|
| "Primary language English, secondary paired local-language versions" | The v1.1 multiple-choice files are English throughout (only 4% of prompts contain any non-ASCII character, across all source-language tags). The middle field of an ID (`en`, `ch`, `ko`, ...) is the question's source language, not the prompt language. Local-language text exists only in `data/questions` (short answer). | No local-language arm. Short-answer scoring needs free-form matching and is a different study. Source language is kept as a covariate (`source_lang`). |
| About 50 calibration + 100 test per culture, about 2,400 items | 5,081 (ID, country) questions over 16 countries, 249 to 366 per country. | Use all 5,081; do not subsample. |
| Items = MC rows | 305,939 MC rows = 5,081 questions x variants that differ only in distractor sets (1 to 1,092 per question, median 20). | One primary variant per question, chosen by a fixed rule (section 3). More variants would be pseudo-replication. |
| Split unit "base question/template cluster" | The same template (`<qtype>-<num>`, 296 of them) is asked about every country and across source languages. | Split and bootstrap by template, not by ID within country. |
| Sixteen cultures | Exactly 16 countries or regions. | All 16 are eligible; none chosen on observed effects. |
| Eight 1-4B models from at least four families | Cached locally: Qwen2.5-1.5B, Qwen2.5-3B, Qwen3-1.7B, Phi-4-mini (two families). | Needs downloads (section 5), which need your approval. |
| k = 3, 5 primary | k = 5 of 6 models is nearly the whole pool. | k = 5 is primary only with the 8-model pool; with 6 models the primary is k = 3 (section 5). |
| 320 questions x 8 models x 10 sampled generations | Letter-logit scoring is deterministic; per-model P(correct) at temperature T follows in closed form from the softmax over A to D. | Replace the sampling microstudy with the closed-form repeatability analysis (section 8). |

## 3. Frozen item construction (`e12_blend_manifest.py`)

- Source: BLEnD commit `7b9c131`, `evaluation/mc_data/v1.1/mc_questions_file-{1,2}.csv`; sha256 of both files in `experiments/blend/input_hashes.json` and asserted by the script.
- Item = one (ID, country) question. Primary variant = lowest numeric MCQID suffix among variants with no `dummy` option; if none exist, the lowest suffix overall (1,207 of 5,081 items, flagged `has_dummy`). Alternative variant (distractor-sensitivity check only) = next lowest suffix whose option set differs (279 items have none).
- Gold letters in the primary variants: A .231, B .253, C .259, D .257. No CulturalBench-style skew.
- Wrong options are other countries' correct answers (`choice_countries`), so every wrong pick has an identifiable source culture.
- Split: 296 templates shuffled with seed 20261203; first 98 calibration (1,592 items), remaining 198 test (3,489 items). Per country: calibration 77 to 118, test 172 to 248. Manifest sha256: `8edb764d9f14f76108dc108f4f5d5cccf32a2c64bb7919e23b0f4d7161284ce1`.

## 4. Protocol (all models identical)

One question per input, chat template of each model, system prompt as in `e07_culturalbench_local.py`, answer by next-token logit among A to D after "Answer: ", bfloat16, `use_kernels=False`. All four letter logits are saved per item, plus tokenizer, revision and template for each model. The Codex-served GPT models are not in the pool: they bring back the batch-generation versus logit confound documented in `reports/cultural_protocol_audit.md` and break the run budget.

Exclusion rule (calibration only): a model whose calibration accuracy is below .35 (chance is .25) is dropped, and the pool is reported as run.

## 5. Model pool (needs your decision)

Cached: Qwen2.5-1.5B-Instruct, Qwen2.5-3B-Instruct, Qwen3-1.7B (Qwen), Phi-4-mini-instruct (Microsoft). Candidate downloads, none gated, sizes read from the Hugging Face metadata:

| Model | Family | Safetensors | License |
|---|---|---|---|
| SmolLM2-1.7B-Instruct | Hugging Face | 3.42 GB | Apache-2.0 |
| OLMo-2-0425-1B-Instruct | AI2 | 2.97 GB | Apache-2.0 |
| granite-3.3-2b-instruct | IBM | 5.07 GB | Apache-2.0 |
| Falcon3-3B-Instruct | TII | 6.46 GB | other (check terms) |

- **Option A** (SmolLM2 + OLMo-2, 6.4 GB): 6 models, 4 families. Primary k = 3, secondary k = 2, 4.
- **Option B** (all four, 17.9 GB): 8 models, 6 families. Primary k = 5, replication k = 3. Free disk is about 43 GB; the weights can be deleted after the run.
- Qwen contributes three correlated models; family-aware reporting is in section 7.
- Llama-3.2 and Gemma-2 checkpoints are gated; they would need you to accept the licences yourself and are not planned.

## 6. Analysis plan (frozen before test logits are opened)

Units: items, clustered by template. Bootstrap: 2,000 resamples with one Poisson(1) weight per template (shared across everything that uses it). Percentile 95% intervals.

Selectors (fit on calibration only): top-k accuracy, greedy coverage, pairwise diversity; minimax variants exploratory. Aggregators: plurality, global competence weighting, per-country competence weighting (shrunk, as in the paper), candidate stacker. References: calibration-best single model, calibration-best per-country router. The decomposition (unavailable, suppressed) is reported for every ensemble, with the candidate-restriction assertion on.

**Primary contrast** (Option B, k = 5; Option A, k = 3): greedy coverage versus top-k accuracy, both with plurality.
- Delta C = macro-country oracle coverage (mean over the 16 countries) of coverage-selected minus top-k.
- Delta A = macro-country plurality accuracy, same difference.
- Success (reversal replicates): Delta C >= +3 points with lower CI > 0, and Delta A <= -1 point with upper CI < 0.
- Replication: the same at k = 3 (Option B).
- Multiplicity: the primary family is {Delta C, Delta A at the primary k}; both must hold. Everything else is secondary and reported with its interval without a pass/fail label.

Secondary: worst-country and lower-quartile-country (mean of the 4 lowest) accuracy and coverage, with each country's sample size; weighted-vote and stacker recovery against plurality and against the calibration-best single model; suppression share of error; family-aware pool (one model per family) as a robustness check.

**Capability matching** (calibration accuracy only): the largest subset with accuracy spread <= 10 points containing >= 4 models from >= 3 families. If none exists, report "infeasible"; the rule is not loosened after seeing test results.

**Mechanism (secondary, new for this paper):** when plurality suppresses a correct member answer, whose answer won? For each suppressed item, take the source country of the winning wrong option (`choice_countries`) and compare the share won by US and UK options with the share expected from the distractor construction. This measures a homogenisation-toward-dominant-cultures effect that capability audits do not.

**Distractor sensitivity:** rerun the primary contrast on the alternative variants; report both and do not choose between them.

## 7. Position and family checks

Per-model letter distributions versus gold; rotation-majority accuracy is not run (no new inference beyond the primary and alternative passes). Family-aware report: pool with one model per family (best by calibration accuracy).

## 8. Repeatability (replaces the sampling microstudy)

For each model and item, P(correct) at T = 1 is the softmax probability of the gold letter over the four letter logits. A "stable specialist win" is an item where exactly one member has P(correct) >= .8 and all others <= .2. Report how often single-member coverage gains are stable specialist wins versus low-probability wins (P < .5), overall and for coverage-selected versus top-k ensembles. This needs no extra inference. A sampled-generation study would measure something different (free-form answer stability) and is not planned for this pool.

## 9. Decision tree

| Outcome | Reading |
|---|---|
| Delta C and Delta A both hold | The reversal replicates on a balanced, capability-comparable pool: move it from "MMLU result" to a supported pattern. |
| Delta C holds, Delta A within +/-1 | Availability gain without a voting cost here; scope the reversal to pools with capability spread. |
| Neither holds | Scope the trade-off to HELM; keep suppression descriptive. |
| Matched subset infeasible | Say so; the capability claim stays tied to CulturalBench. |
| Weighted vote or router recovers most of the loss | Present it as a practical diagnostic and simple remedy. |
| Recovery lowers lower-quartile-country accuracy | Make the overall versus weakest-country trade-off the result. |
| Intervals wide | Report unresolved. There is no expansion rule: the study already uses every BLEnD MC question. The alternative variants are not independent items. |

## 10. Freeze procedure and run order

1. Commit this file, `e12_blend_manifest.py`, `experiments/blend/manifest.csv`, `experiments/blend/input_hashes.json` before any inference.
2. After your model decision, download the approved checkpoints; record repo, revision and sha256 per file.
3. Score the 1,592 calibration items for all models (throughput, format and the .35 exclusion rule). Write the analysis script and commit it using calibration data only.
4. Only then score the 3,489 test items (primary variant), then the alternative variants. Test logits are written once and hashed.
5. Run the committed analysis script unchanged. Any deviation is listed in the write-up.

Compute: about 5,081 items x 8 models = about 40,600 forward passes for the primary run (the CulturalBench permutation run did about 5,000 per model in a few minutes on the 4060), and about the same again for the alternative variants.

## 11. Limits stated in advance

BLEnD has been public since 2024; models released later may have seen it (contamination cannot be ruled out). Only 296 templates support the clustering (198 in test), so intervals are wide for country-level minima. Source language is a covariate, not a language arm. The pool is small models only, so findings do not extend to frontier ensembles. Distractors are other countries' answers, so wrong options are culturally meaningful, which differs from CulturalBench.

## Addendum 1 (2026-12-03, before any inference): amendments after the Codex review

Source: `review-stage/BLEND_PREREG_REVIEW.md` (Codex gpt-6.1, medium). The manifest, split seed and primary variants are unchanged. No model has been run on BLEnD at the time of writing. Where this addendum conflicts with sections 1 to 11, the addendum governs.

1. **Matched pool (replaces the matching rule in section 6).** Matching uses calibration micro-accuracy. Keep spread <= 10 points and >= 3 families; the matched analysis uses **k = 3**, only if >= 4 models qualify. Subset = the largest qualifying one; ties go to the smaller accuracy spread, then the lexicographically first model list. If fewer than 4 qualify, report "infeasible". Matching is an operational capability control, not proof of equal capability. If exclusions leave fewer than 6 models, the primary k becomes 3 (set by pool size alone, never by effects).
2. **Variants.** The alternative is a *variant sensitivity* check, not a distractor-only check: it changes gold text on 89 items (52 test). Compare primary and alternative on the same eligible items with the selectors, members and aggregators fitted on the primary calibration data; also report the subset with unchanged gold text. 171 test items have no alternative.
3. **Mechanism ("whose answer won").** Report dummy winners separately (878 test items carry dummy options). Expected share = per item, the fraction of its three wrong options tagged US/UK, taken over the same suppressed items with the same macro-country weights. Report by gold-letter position. Option lists are alphabetically sorted, so conclusions are limited to over-representation of US/UK-tagged distractor content under this presentation, not cultural homogenisation.
4. **Decision tree (section 9).** Full-pool replication and matched-pool evidence are reported separately. "No voting cost" requires the Delta A interval to lie inside +/-2 points; otherwise "unresolved". Macro-country success is an average-country analogue of the MMLU reversal, not a replication of the worst-subject headline. The success rule shows directions plus practical-size point estimates, not that population effects exceed +3 and -1 points. k = 3 is a replication, never a second route to primary success.
5. **Fixed analysis choices.** Calibration accuracy for exclusion, ranking and matching is micro-average over items. Selectors use micro-average coverage and accuracy on calibration (the existing implementation); evaluation is macro-country; the mismatch is intentional. Ties: selector subsets, model ranks and plurality ties break toward higher calibration accuracy, then model name order. Aggregator hyperparameters as in the paper (gamma = 5, tau = 20, stacker L2 = 1), no tuning; the calibration-selected aggregator is the one with highest calibration accuracy under 5-fold cross-validation split by template. Family map: Qwen (three models), Microsoft, HuggingFace, AI2, IBM, TII; the family-aware pool takes the best-calibration model per family and uses the primary k capped at its size. Weakest-country statistics use each method's own lowest countries and also a common set (the lowest four under top-k accuracy on calibration).
6. **Bootstrap.** Recompute each country's weighted denominator in every replicate, then average the 16 country rates equally. Intervals condition on calibration-fitted selectors and models.
7. **Leakage wording.** The split holds out template IDs, not semantic topics. Related templates cross it (for example, which sports women watch versus play) and 351 option strings occur in both. The claim is generalisation to held-out templates within overlapping cultural topics.
8. **Repeatability (section 8).** The quantities are restricted letter probabilities (softmax over A to D) and "high-confidence singleton-correct items"; they are descriptive diagnostics, not empirical stability. Contamination limits reading the results as novel knowledge but not the coverage-versus-aggregation contrast.
9. **Scorer provenance.** `e12_blend_score.py` is amended before calibration scoring to record the resolved model revision, a rendered prompt sample and a letter-token check (each letter one token, tokenised in context after "Answer: ").

## Addendum 2 (2026-12-03, before any test scoring): model pool changed from Option B

The four planned downloads (SmolLM2-1.7B, OLMo-2-1B, granite-3.3-2b, Falcon3-3B, 17.9 GB) are infeasible on this connection: measured throughput to Hugging Face is about 0.05 MB/s (a 3.4 GB file reached about 0.9 GB in 90 minutes and stalled twice). They were cancelled with no model from them scored.
The pool is therefore the five checkpoints already on disk: Qwen2.5-1.5B-Instruct, Qwen2.5-3B-Instruct, Qwen3-1.7B (Qwen), Phi-4-mini-instruct (Microsoft), SmolLM3-3B (Hugging Face). SmolLM3-3B was already cached; it was not chosen after seeing any BLEnD result. Consequences under the rules already fixed:
- Three families. The matched-pool rule (>= 4 models, >= 3 families, spread <= 10 points) is feasible only if SmolLM3-3B passes the .35 exclusion and its calibration accuracy lies within 10 points of the other three members of a qualifying subset (including at least one non-Qwen model each from Microsoft and HF). Otherwise "infeasible" is reported.
- With fewer than 8 models the primary k is 3 (Addendum 1, item 1, and section 5 Option A rule). The primary contrast is greedy coverage versus top-k at k = 3 over five models; k = 2 and 4 are replications. At k = 3 of 5 the selectors can still differ, but power is lower than for k = 5 of 8, and a null result is "unresolved", not evidence of absence.
- The family-aware robustness pool has three members (one per family), so k = 3 equals the whole pool and carries no information; it is reported as a pool-diversity check only.
- Qwen contributes three of five members, so the pool is Qwen-heavy; this is stated as a limitation.

## Addendum 3 (2026-12-03, before any test scoring): implementation repairs and pinned choices after the second Codex review

Source: `review-stage/BLEND_ANALYSIS_REVIEW.md`. Repairs are in `experiments/e12_blend_analysis.py` (committed with this addendum); the manifest, pool (Addendum 2) and primary thresholds are unchanged.
1. **Mechanism.** Winners are the actual plurality predictions (the earlier tie reconstruction was wrong on 44 of 261 suppressed items). Dummy winners are counted separately but stay in the denominator of the US/UK share with indicator 0. Expected share = per-item fraction of the three wrong options tagged US/UK on the same suppressed items. Countries with no suppressed items drop out of the equal-country average; results are also reported by gold-letter position. Reading limited to over-representation of US/UK-tagged distractor content under alphabetical option order.
2. **Dry-run diagnostics** are computed within each held-out fold and combined item by item; probability columns are restricted with the benchmark when a model is excluded.
3. **Variants.** `--variant alt` evaluates primary and alternative on the identical eligible items and on the unchanged-gold-text subset, with fits from primary calibration and shared template weights; no primary-success label is attached to the alternative.
4. **Recovery and weakest countries.** The selected aggregator (highest 5-fold template-grouped calibration accuracy, ties in the order plurality, acc_weighted, country_competence, stacked) is compared with plurality and with the calibration-best single model (worst-country, lower-quartile and common-set statistics included). Selection of members used all calibration labels, so the cross-validation is conditional, not a nested estimate. The common weakest-country set is the four countries with lowest in-sample calibration plurality accuracy of the top-k accuracy ensemble at the primary k.
5. **Secondary k.** k = 2 and 4 are reported as replications; k = 3 is the only primary.
6. **Tie rules.** Pool models are ordered alphabetically by name, so every index tie (selectors, rank, plurality) resolves by accuracy and then name.
7. **Equivalence reading.** "No voting cost" requires the 95% interval of Delta A (macro) inside +/-2 points; otherwise unresolved.
8. **Degenerate checks stated in advance.** With five models in three families, the matched pool equals the full pool and the family-aware pool at k = 3 contains all three representatives; both repeat or trivialise the primary comparison and give no independent corroboration.
9. **Scorer metadata.** The `letters_single_token_distinct` field records that the four letters are distinct single tokens; the prompt ends in a space token ("Answer: "), so the scored letters are the bare-letter tokens. This is the same protocol used for CulturalBench. The metadata field was renamed from `letter_ctx_single_token`, which overstated what it checked; scoring is unchanged.
10. **Dry run.** In the dry run on held-out calibration halves the greedy and top-k sets differed, with Delta C and Delta A both uncertain; it is a code check and not evidence for or against the reversal.
