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
