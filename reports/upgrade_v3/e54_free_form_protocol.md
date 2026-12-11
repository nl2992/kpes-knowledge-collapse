# E54 free-form multilingual arm (FROZEN 2026-12-11, before any generation)

Decision context: the 2026-12-05 rule said E16 would be dropped if pilot v2 failed and not retried "without a new budget decision". Pilot v2 (Qwen3-1.7B) gave match 12.5%, containment 14%, 3% truncated, but 4 of 16 countries at zero (Ethiopia, North Korea, Northern Nigeria, West Java), so the gate failed. The user has now explicitly asked for the free-form arm ("Free-form arm", 2026-12-11) with local compute approved; that is the new budget decision. Scope is deliberately small and descriptive; it is NOT the old five-model sampled design.

## Design
- Items: the 200 BLEnD short-answer questions of E16 (`data/raw/blend/e16_pilot/sample.json`, 16 countries, seed 20261207), local-language question text; gold = agreement-supported (count >= 2) local-language answer groups. Few-shot examples: the frozen `e16_pilot_v2/examples.json` (3 per country, outside the sample).
- Models (all local, cached): Qwen2.5-3B-Instruct, Phi-4-mini-instruct, SmolLM3-3B, Llama-3.1-8B-Instruct (4-bit), Qwen2.5-7B-Instruct (4-bit). Thinking disabled where the template has it. One greedy generation per item and model, max 48 new tokens, newline stop, same system line as pilot v2. Total 1,000 generations.
- Matching (frozen, same as pilot v2): primary = strict normalised phrase equality of the first sentence against an agreement-supported alias (E16 `norm`); secondary = whole-word/substring containment (reported separately, never mixed into the primary). No language-specific rules; no gold used to define answer classes.
- Free-text plurality: answer-equivalence classes are exact normalised-string classes of the generations (independent of correctness); ties broken by pre-fixed model order Qwen2.5-7B, Llama-3.1-8B, Qwen2.5-3B, Phi-4-mini, SmolLM3-3B (descending dev-ish capability, fixed now).

## Endpoints (descriptive; no hypothesis test claimed)
1. Per-model and pooled match rate; per-country match rate; countries at zero.
2. Pool coverage (any member matches), plurality accuracy (5 members) and best single, and the free-form **suppression share** of plurality error = (some member matches and plurality does not) / (plurality wrong); unavailability share = no member matches.
3. Same for the 3 small members and for the 2 strong members separately, to see whether the structural finding (suppression is a large share) appears when answers are free-form.
4. 95% intervals: bootstrap over item clusters defined by the numeric template id (the part of the item ID after the last hyphen), 2,000 draws, seed 54.

## Gates and limits (stated before running)
- Validity gate for any statement about suppression: pooled strict match >= 10% for at least 4 of 5 models and fewer than 3 countries at zero for the pooled ensemble; otherwise the arm is reported as a feasibility result only.
- **No independent human annotation is available.** Matching error is language-dependent (strict equality misses valid paraphrases, transliterations and count-one answers); results are therefore lower bounds on correctness and cross-language rate comparisons are not valid. This is the main unmet requirement of WP7.2 and remains unmet.
- n = 200 items (12-13 per country): country-level numbers are descriptive only; greedy single generations, so no reliability (WP7.1) claim is possible from this arm.
- Contamination of BLEnD is unknown.

## Implementation note 1 (2026-12-11, after Qwen2.5-7B finished and Llama-8B had 50 of 200 items; no outcomes inspected)
Llama-8B generation ran about 15 s per item (GPU draw ~25 W, overhead-bound), apparently from `generate(stop_strings=["\n"])` rebuilding a vocabulary table each call. Replaced by a custom stopping criterion that stops once the decoded continuation contains a newline. Greedy decoding is unchanged and only the first line is ever used, so outputs are the same by construction; the Qwen2.5-7B file (stop_strings) and Llama's first 50 items are kept. If the first lines differ on a spot check of 10 re-generated items, I will say so here.

## Implementation note 2 (2026-12-11, no outcomes inspected): result-key bug found and fixed
Item IDs repeat across countries (the 200 sampled items have only 166 unique IDs), and the first generation runs keyed results by ID alone, so items from later countries were skipped or overwritten. Caught when the Qwen2.5-7B file held 166 entries. All outputs from those runs (Qwen2.5-7B complete-but-collapsed, Llama 50 items) were moved to `data/raw/blend/e54_invalid_idkey/` unread and discarded; generation restarted from scratch with keys `country|id` (script and analysis updated). Note 1's spot-check promise is moot since all models regenerate under the same (newline-criterion) code.
