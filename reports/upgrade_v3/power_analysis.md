# Power analysis (WP9.1) — PRELIMINARY, development-estimated, 2026-12-09

Status: preliminary. The final sample size must be frozen in `confirmation_protocol.md` after the method and its comparison (method vs strongest cost-matched baseline) are fixed; the numbers below use the deployed R3p override vs plurality, the only paired policy contrast available so far.

## Estimates (INCLUDE E24+E29+E30, 8,900 items, 30 languages, 356 item clusters; per-item gain g_i in {+1 recovered, -1 destroyed, 0})
- Mean gain +1.494 pp (matches the +1.49 in E31). Paired SD of g_i = 0.374 (14.0% of items change).
- iid SE = 0.397 pp. Cluster-robust SE: item clusters 0.410 pp (design effect 1.07); languages (30) 0.436 pp (design effect 1.21). With only 30 languages the language-level SE is itself noisy.
- Sanity check against E37: at n = 1,789 with sd .374 and deff 1.2, the 80%-power minimum detectable effect (two-sided .05) is 2.7 pp; E37 reported ~2.5 pp (its macro-language weighting inflates SE to ~1.4 pp). Consistent.

## Items needed for 80% power, two-sided alpha .05: N = ((1.96+0.84) * sd / effect)^2 * deff
| Scenario | paired sd | design effect | +1 pp | +1.5 pp | +2 pp | +4 pp |
|---|---|---|---|---|---|---|
| dev-estimated (14% change) | .374 | 1.2 | 13,174 | 5,855 | 3,294 | 823 |
| dev-estimated | .374 | 2.0 | 21,957 | 9,759 | 5,489 | 1,372 |
| smaller change rate (~6%) | .25 | 1.2 | 5,887 | 2,616 | 1,472 | 368 |
| smaller change rate (~6%) | .25 | 2.0 | 9,811 | 4,360 | 2,453 | 613 |
| larger change rate (~25%) | .50 | 1.2 | 23,547 | 10,465 | 5,887 | 1,472 |
| larger change rate (~25%) | .50 | 2.0 | 39,244 | 17,442 | 9,811 | 2,453 |
With two endpoints (Bonferroni, alpha .025 each), the +2 pp row for sd .374 / deff 1.2 rises from 3,294 to 3,989.

## Implications
- The pre-set minimum success (+2 pp over plurality, +1 pp over the strongest cost-matched baseline) needs roughly 3,300-5,500 items for the first and about 13,000+ for the second at the dev-estimated change rate. The +1 pp cost-matched contrast is the binding constraint and is likely out of reach for a single confirmation set unless the method changes few items (small sd) or the baseline contrast is highly correlated (small paired sd). Estimate that paired sd from the E39/E44 development outputs before freezing N.
- Verification calls make the design cost scale with N: 5,000 items x (3 members + ~5 verifier passes) is feasible locally only with small verifiers.
- Replace this normal-approximation table by a cluster-level simulation once the confirmation benchmark and its cluster structure are fixed (WP9.1 asks for simulation where clustering is substantial).
- Not yet done: macro-language (as in E37) vs micro endpoint choice; lower-quartile non-inferiority margin; multiplicity across regimes.

## Addendum (2026-12-10): anchor-cascade contrasts (E47 dev items; experiments/e47_items.npz)
| Contrast | Dev mean | Paired SD | Design effect | N for 80% at dev mean | N at 70% of dev mean | N at +1.0 pp |
|---|---|---|---|---|---|---|
| cascade50 - anchor | +1.39 pp | .38 | 1.11 | 7,023 | 14,333 | 13,633 |
| full pool - anchor | +1.52 pp | .45 | 1.25 | 8,612 | 17,576 | 19,816 |
| cascade50 - random cascade | +0.87 pp | .31 | 1.09 | 11,768 | 24,016 | 8,808 |
(formula as above, minimum design effect 1.2 applied.) The planned confirmation set (10,624 items) is adequate if the true effect is >= ~1.1 pp, underpowered below it. Secondary contrast S1 is underpowered at the dev effect (needs ~11,800).
