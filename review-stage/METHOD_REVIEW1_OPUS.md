# Method review 1 (Opus reviewer standing in for Codex, rate limited to 2026-12-26 17:00), 2026-12-22

Score 5/10 as the paper stands, not ready. P0 (group-conditional weights plus gate) rejected: strawman baseline (Gemma-2-9B alone beats the fused 8B system), per-language weights add +0.03 to +0.32, gate is a cascade.

Recommended Design A: order-crossed calibrated fusion of Gemma-2-9B, Qwen2.5-7B, Llama-3.1-8B (each member sees a different option order, global weights fit on INCLUDE development only).
Co-primaries: H1 beats the strongest single model; H2 beats that model asked over K option orders (matched passes). Unconditional pass estimate about 28%.
Confirmatory data (untouched, public): TUMLU-mini, KMMLU, GreekMMLU, EusExams (eu), IndoCareer, about 13,000 items, deduplicated against every local INCLUDE file.
Score if H1 and H2 pass: 6.5/10; if only H1: 5.5.

Scouting by the reviewer (inspected data, planning only): Gemma+Qwen7B+Llama8B minus Gemma +0.92 [0.32, 1.63] (held-out development languages), +1.72 (E48), +1.91 (E49). Learned weights do not beat uniform pooling with strong members.

## Prescriptions
- P1 free the GPU; cluster E49 by sample_id in E94.
- P2 pilot: three models, two extra option orders, 8,900 development items. GO only if crossed fusion minus Gemma over K orders >= +0.6 with one-sided 90% lower bound > 0 (leave-language-out).
- P3 score Qwen3-8B on development items; if it beats Gemma it becomes anchor and baseline; recheck P2.
- P4 build confirmatory set (four options, one label, dedup, prompts <= 1024 tokens, frozen IDs and SHA-256).
- P5 dry run of the analysis with shuffled labels.
- P6 freeze protocol, revisions, orders, temperatures, weights, K, gate, item hash, script; commit before any confirmatory logit.
- P7 score (resumable). P8 analyse once, report everything. P9 independent audit of numbers.
- P10 rewrite only if both co-primaries pass. P11 if P2 or a co-primary fails: submit the analysis paper, report the matched-compute result briefly, no method claim, no shopping for another benchmark.

## Protocol detail
Secondary (Holm): H3 crossed > same order; H4 retention above plurality; H5 gate loses <= 0.5 pt, comparator Gemma re-asked on gated items; H6 lowest-accuracy language quartile lower bound > -1.0.
Statistics: language-stratified bootstrap over language x subject clusters, 10,000 draws; sensitivity t-interval and sign-flip on language means. Three option orders per item (original plus two hash-derived with no option keeping its position). Baselines: each single model, strongest over K orders, plurality, uniform log and linear pools, uncalibrated pool, most confident member, prior correction, 3B cascade, same-order fusion. Unfinished by 2026-12-29: report incomplete.
