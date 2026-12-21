# E90 fresh-data confirmation on MMLU-Pro (frozen 2026-12-21, before any E90 accuracy table or analysis output was inspected)

Purpose. Close C13 (E73) as far as local compute allows. Every earlier benchmark was used to develop or tune a rule, so this run scores a benchmark no earlier experiment used, with an independent calibration split, and applies the rules exactly as frozen in E69b, E73 and E82. Nothing is tuned on these data.

## Data and pool
- Benchmark. TIGER-Lab MMLU-Pro test split, 12,032 items, ten options, native letter answers, 14 categories used as groups.
- Pool. The 12 locally cached instruction models in `e90_score.py` (Qwen2.5-1.5B, Qwen2.5-3B, Qwen2.5-7B (4-bit), Qwen3-1.7B, Phi-4-mini, SmolLM3-3B, SmolLM2-1.7B, Granite-3.3-2B, Falcon3-3B, Llama-3.1-8B (4-bit), Gemma-2-9B (4-bit), Mistral-7B-v0.3 (4-bit)). Answer = argmax over the ten letter logits after the E24-style zero-shot chat prompt. No sampling, no chain of thought, one pass per item and model. Prompt, truncation (1,536 tokens) and letter tokens are fixed in `e90_score.py` before the full run.
- Bench build. `E`, `codes` (0 to 9), `gold`, groups = category, `invalid = -1`. Nothing is dropped.
- Subsets. Primary confirmation set P = items whose `src` is not `ori_mmlu` (stemez, theoremQA, scibench, 5,222 items). These are new items rather than the MMLU questions behind HELM MMLU. Secondary set S = `ori_mmlu` items (6,810), which overlap in source with HELM MMLU and may share training exposure. The pooled set is reported as a third row. The primary claim uses P only.

## Scenarios
Same generator as E74 and E69: k in {3, 5}; split seeds 0 to 4, 10 to 14 and 20 to 24 through `grouped_split` (80/20 by group); ten initial-pool draws per seed with `max(k + 2, M // 2)` members (seed 6900 + split seed). Four actions as in E74: expand, coverage selection, weighted aggregation, joint. Policies: diagnosis rule v2 (expand if the pool-absence share is at least 0.50, otherwise subject-competence weighted voting), calibration-accuracy selection, always-expand, status quo, strongest single model. Calibration-only tie-breaking. Confidence intervals by cluster bootstrap over (k, seed) cells, 2,000 resamples.

## Frozen hypotheses and criteria (reported as measured, missed criteria stay in the paper)
- H1 (E73 endpoint). Diagnosis rule v2 is non-inferior to calibration-accuracy selection with margin 0.5 pp (lower interval bound above -0.5 pp) while using one calibration evaluation instead of four, and gains at least 1.5 pp over the status quo ensemble. Lenient: non-inferior and a positive gain over the status quo.
- H2 (E82 replication). Coverage selection does not improve plurality accuracy over accuracy top-k (difference at most 0.5 pp). Lenient: negative or null in at least two thirds of cells.
- H3 (decomposition). The three stage shares are reported for k = 3, 5, 8 on the full 12-model pool for P, S and the pooled set. Descriptive only. The same split is used for calibration and test.
- H4 (E68 regime law). The E68 regime model fitted on the four earlier benchmarks (no refit) predicts retention on this benchmark. Success: MAE at least 10% lower than the best baseline of E77. Lenient: at least 5%.
- H5 (aggregation). Subject-competence weighted voting changes plurality accuracy by a positive amount (paired interval above zero) in the primary set P.

## Power
P has 5,222 items, so the per-split test set is about 1,044 items. The item bootstrap standard error of a paired gain with per-item SD of 0.40 is about 1.2 pp per split and shrinks across 15 seeds. Scenarios share items, so the interval is by cluster bootstrap. The E73 reference for the 0.5 pp non-inferiority margin was about 7,000 items. This run is below that for P alone, so a lenient pass on H1 is the realistic outcome, and an interval wider than the margin is reported as not established.

## Compute and cost
12 models x 12,032 items = 144,384 forward passes, `logits_to_keep=1`, bf16 for models up to 3B and bitsandbytes 4-bit for the 7B to 9B models, one RTX 4060 laptop GPU. Wall-clock per model is written to the run log and reported.

## Deviations
Any change to the above after the scoring run starts is listed in `e90_results.md` under "Deviations".

## Deviations (recorded 2026-12-21, after scoring but before any E90 accuracy comparison or analysis output)
- Pool reduced from 12 to 9 models. The three 4-bit 7B to 9B models other than Qwen2.5-7B (Llama-3.1-8B, Gemma-2-9B, Mistral-7B-v0.3) were dropped. Llama-3.1-8B reached about 5,600 of 12,032 items after about 14 hours on the 8 GB GPU and was slowing on longer items, so the run was stopped. Its partial scores are not used. The initial-pool size rule `max(k + 2, M // 2)` gives 5 members for k = 3 and 7 for k = 5 with M = 9. The k = 8 decomposition needs 8 of 9 models and remains possible. This change was driven by compute time. The only per-model accuracies seen before the decision were the pilot check of Qwen2.5-3B (28.5% on 200 items) and the build-time printout after the decision.
