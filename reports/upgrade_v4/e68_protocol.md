# E68 protocol (frozen 2026-12-20, before any E68 number was computed)

Purpose. Establish whether the stage structure of ensemble error (pool absence, selection omission, suppression) varies in a predictable way with ensemble properties after capability is controlled. Cached outputs only, no model calls. Four benchmarks (HELM MMLU 79 models, LRB small 20, LRB flagship 12, CulturalBench 10).

## E68A matched small/frontier comparison
Questions common to both LRB pools (1,434, from aime, gpqa, livecodebench and livemathbench). The small pool is sampled to 12 models (400 random draws) to match the flagship size. Top-k by calibration accuracy (calibration half), k in {3,5,8}, plurality, test half. Report pool absence, selection omission, suppression as shares of error and of questions, for small12 and flagship. Descriptive; the contrast of interest is whether the pool-absence share differs at matched questions and matched pool size.

## E68B controlled ensembles
Random 50/50 question split (three seeds). Features computed on half A, outcomes on half B. Ensembles of size k in {3,5,8}, up to 150 per scheme and k, drawn from the full pool of each benchmark. Schemes: random; matched capability (all members from the low, mid or high accuracy tercile); imbalance (one top-tercile member with the rest from the bottom tercile, high; half and half, mid); family (all members from one family, or all from distinct families, where enough families exist); dependence (greedy assembly of members with the lowest or the highest mean pairwise error correlation on half A).
Features (half A). capability = mean member accuracy; imbalance = standard deviation of member accuracy; dependence = mean pairwise phi of error indicators; family diversity = distinct families divided by k.
Outcomes (half B), plurality with ties broken by the best half-A member. Unavailable = no member correct; suppression = some member correct and plurality wrong; retention = P(plurality correct given some member correct); suppression share of error.
Families come from name keywords (llama, qwen, deepseek, gemma, mistral, phi, gpt, gemini, claude, glm, yi, olmo, intern, ...), otherwise the first name token.

## Success criteria (lenient, fixed now)
S1 Two regimes. Within accuracy bins of width 0.03 on mean member accuracy, ensembles in the top imbalance tercile have retention at least 0.03 lower than those in the bottom tercile (pooled over bins), in at least 3 of 4 benchmarks at k in {5,8}.
S2 Persistence after capability matching. The S1 sign is the same in all three splits, and the pooled bootstrap interval over ensembles excludes zero in at least 3 of 4 benchmarks.
S3 Prediction. A prespecified linear model for retention (capability, imbalance, dependence, family diversity, k) has lower mean absolute error than the accuracy-only model (capability, k) when trained on three benchmarks and tested on the fourth, in at least 3 of 4 held-out benchmarks, and in leave-one-family-out on HELM.

## Conditional tree
S1 to S3 met: report a quantitative regime model and its transfer. S1 met, S3 not: report regimes as descriptive and name what explains the interaction. Neither: report capability confounding and stop attributing the reversal to dependence or diversity.

## Disclosure
Ensembles share models and questions, so bootstrap intervals over ensembles understate dependence. Sign consistency over splits and benchmarks is the main evidence. All choices above were fixed before running.
