# E61 — extension of the E59 permutation audit on 400 new items (frozen before scoring)

Date frozen 2026-12-13. E59 (200 items) left the primary interval wider than the +/-5 pp bar (D +3.3 pp [-5.0, +11.2]). E61 is a **new confirmation set**, disjoint from E59's 200 items, not a rerun and not a re-analysis of E59. E59's result and verdict stand unchanged whatever E61 shows.

**Items.** 400 E48 items not in `experiments/e59_items.txt`, drawn without regard to correctness: per-language shuffle (seed 20261213), round-robin across the 41 languages until 400. Hash logged by the scorer; ids in `experiments/e61_items.txt`.
**Everything else identical to E59:** four frozen models, E48 prompt, frozen temperatures, 24 permutations (identity from cached E48 logits), accounting definitions, primary endpoint D (mean over 24 permutations of the suppression share minus the identity-order share), paired cluster bootstrap (E48 language|subject clusters, 2,000 draws, seed 5, 95%), secondary endpoints as E59.
**Cost.** 400 x 23 x 4 = 36,800 new passes (cap 37,000).
**Rule (same as E59, applied to the new 400 alone).** Robustness within +/-5 pp is claimed only if the whole 95% interval lies within (-5, +5); otherwise "sensitive or imprecise". Run once. A pooled 600-item estimate is descriptive only and is not computed here.
**Disclosure.** E59's tie-break/secondary definitions were frozen in the E59 protocol; no change.
