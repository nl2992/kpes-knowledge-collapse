# E38 identification diagnostics (development; CPU; from e31_pairs.npz; experiments/e38_diagnostics.py -> e38_diagnostics.json)

Population: 8,900 INCLUDE items (30 languages), fixed 3-model ensemble; 6,546 have a competing candidate, 2,354 do not (all members agree).

| Partition of the 6,546 pairs | n |
|---|---|
| only plurality correct (destructible) | 2,520 |
| only challenger correct (recoverable) | 1,807 |
| both correct | 0 (impossible: single gold among 4 options, a0 != a1) |
| neither correct (selection failure; challenger is also wrong) | 2,219 |

Deployed R3p (override if p1 - p0 > 0): 1,925 overrides = 691 recovered + 558 destroyed + 676 on neither-correct pairs (no effect). Net +1.49 pp. It leaves 1,116 recoverable pairs unrecovered and protects 1,962 correct pluralities.
- **Headroom captured** (net R-D over the 1,807 recoverable): **7.4%** vs the pre-set 15% minimum. Gross recovery captures 38% of recoverable pairs.
- **Frontier** (sweep of the override fraction by the dp score): best retrospective net is +1.56 pp at overriding ~20% of pairs (R=497, D=358), barely above the deployed +1.49; so a threshold on dp has no room beyond this. Retrospectively selected, not a result.
- **Subgroups:** per-language net gain (30 languages): min -4.0, Q25 -0.36, median +1.0, max +6.4 pp; 9 of 30 languages have negative net gain. (Full table in the JSON.)
- **Support structure does not separate:** among overrides, recovered vs destroyed have the same challenger support (1.0 vs 1.0) and nearly equal plurality support (1.61 vs 1.60); mean dp .098 vs .082. These simple counts carry almost nothing.
- Selection vs override failure: 2,219 pairs (34%) have neither candidate correct, so even a perfect override rule cannot fix them (the best challenger is chosen by the stacker, not by the oracle); the 1,807 recoverable pairs are the full ceiling for this pair construction.

Not yet done from WP2.1: capability-regime comparison, model-family breakdown, headroom under varied information sets, specialist-competence and minority-confidence incremental tests (E40).
