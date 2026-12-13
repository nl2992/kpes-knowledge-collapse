# E59 — option-position audit of the suppression accounting (frozen before scoring)

Date frozen 2026-12-12. Origin: ARIS review item 3 (docs/reviews/aris_next_runs_2026-12-12.md). Tests whether the availability/suppression accounting depends on option order.

**Items.** 200 of the 10,624 E48 confirmation items, drawn without regard to correctness: shuffle each of the 41 languages' items (seed 20261212), then take items round-robin across languages (sorted names) until 200. Item ids hashed in `experiments/e59_items.txt`. Same 4-model frozen pool as E48 (Llama-3.1-8B 4-bit, Qwen2.5-3B, Phi-4-mini, SmolLM3-3B), same prompt (`e24_score.prompt`, "Answer:" prefix, " A".." D" tokens), same frozen temperatures T=[7,2.75,3,2] and nothing refit.

**Design.** All 24 permutations of the four options. Permutation pi shows original option pi[j] at displayed position j. The identity permutation is the E48 logits (cached, reused). New passes: 200 x 23 x 4 = 18,400 (cap 19,200). Predictions are mapped back to original options.

**Accounting (per permutation).** Pool prediction = argmax of the sum of temperature-scaled log-softmax over the four models (the frozen E47 combiner without the anchor gate). An item is *unavailable* if no member's argmax is correct, *suppressed* if some member is correct but the pool is wrong. Suppression share = suppressed / (unavailable + suppressed) over the 200 items.

**Primary endpoint.** D = mean over the 24 permutations of the suppression share minus the identity-order share. Paired item-cluster bootstrap (clusters = E48 language|subject clusters, 2,000 draws, seed 5, 95% interval). **Rule:** quantitative robustness is claimed only if the whole 95% interval lies within +/-5 percentage points; otherwise the report says "sensitive or imprecise". No claim of independence from the main pool.

**Secondary (descriptive).** (a) Same endpoint using the plurality of the three small members (E55-style, calibration-rank tie-break Qwen, Phi, SmolLM3 order of E47). (b) Per-model accuracy by permutation (min, mean, max) and displayed-letter distribution (A-D shares, all 24 permutations). (c) Permutation-averaged member (mean log-softmax over the 24 permutations mapped to original options) accuracy vs identity-order accuracy per model. All 24 permutations and all languages are reported; nothing is dropped.

**Power note.** 200 items and a +/-5 pp window: a null result will often be "imprecise"; that outcome is reported as is, not rerun with more items.
