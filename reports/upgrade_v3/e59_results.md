# E59 results — option-position audit (protocol: e59_permutation_protocol.md, frozen and committed before scoring)

Run once on 2026-12-12 (ARIS item 3). 200 E48 items (41 languages, round-robin), all 24 option permutations, four frozen models, E48 prompt and frozen temperatures; identity order is the cached E48 logits. 18,400 new passes (cap 19,200), 0 contextual token mismatches.

**Primary (pre-set rule): robustness NOT claimed.** Suppression share of pool errors (four-model calibrated log-prob sum; unavailable = no member right, suppressed = a member right but the pool wrong): identity order .525 (48 unavailable, 53 suppressed), mean over 24 permutations .558 (range .490 to .648). D = +3.3 pp, 95% interval [-5.0, +11.2] (cluster bootstrap). The interval is not within +/-5 pp, so the report is "sensitive or imprecise", not "robust". The point estimate does not indicate that permutation reduces suppression, but the interval does not establish equivalence within 5 points, so sensitivity to option order cannot be ruled out (wording revised 2026-12-15; numbers unchanged).

**Secondary (descriptive).** Plurality of the three small members: identity .385 (64 unavailable, 40 suppressed), permutation mean .454 (range .385 to .534), D = +6.9 pp [-1.8, +15.2]. Averaged over the 24 orderings both parts stay large (pool: 46.3 unavailable and 58.4 suppressed of 200; three-member plurality: 59.6 and 49.7), so neither part disappears.

**Position effects.** Accuracy range across permutations: Qwen2.5-3B .375-.465, Phi-4-mini .380-.500, SmolLM3 .370-.465, Llama-8B .395-.490. Phi-4-mini picks displayed B 43.8% of the time (A 20.7, C 23.4, D 12.1). Permutation-averaged members are more accurate than identity-order members for Phi (.470 vs .425), SmolLM3 (.425 vs .395) and Llama (.495 vs .445), and not for Qwen (.405 vs .420); the E48 identity order is therefore a mildly pessimistic single presentation for three of the four models.

**Limits.** 200 items, 41 languages (about 5 per language), 124 clusters; the +/-5 pp window is narrow for this n, as the protocol warned. One benchmark (INCLUDE items). No rerun with more items.
