# ARIS research review — 2026-11-28

ARIS `research-review` workflow. Reviewer: Codex CLI 0.171, model `gpt-6.1-sol`, reasoning effort `ultra`, read-only sandbox, one thread (`01a220c6-f7cb-7391-8d42-ebd53dd3a4d7`). Rubric: HKUSTDial Supervisor-Skills (`idea-evaluator`: five dimensions, fatal-flaws audit, lifecycle/capability fit; `tech-paper-template`: logic chain). Calibration: a realistic ACL long-paper bar.
Briefs: `RESEARCH_REVIEW_REQUEST.md`, `RESEARCH_REVIEW_ROUND_2.md`. Raw responses: `.aris/traces/research-review/2026-11-28_run01/`.

## Scores
| round | score | HKUSTDial verdict |
|---|---|---|
| 1 | 6/10 | Accept with Revisions, pending E4/E5 |
| 2 (revised plan adopted, still no results) | 7/10 | Accept with Revisions |
| expected if outcome (b) holds on two benchmarks and beats Greedy MI / Comp-MoA | 8/10 | — |

Five dimensions: Higher 6, Faster 5, Stronger 8, Cheaper 6, Broader 6. Lifecycle fit: Yellow. No fatal flaw.

## What the reviewer verified as correct
- The E1 numbers reproduce from the raw HELM data, including an independent IPF reimplementation. The median ratio is 0.957, 0.874 and 0.809 at k = 3, 5 and 8. The loader matches Kim et al. (agreement-when-both-wrong 0.6035 vs 0.6033, r = 0.99994).
- The max-ent construction is sound, and so is the question-level bootstrap with a refit in each resample.

## Main criticisms
1. The main contribution (E4/E5, KPES-3) has no evidence yet, and `src/kpes/select` is empty.
2. The increment over prior work isn't isolated. The paper needs the same robust optimizer without the uncertainty term, plus Turkmen Greedy MI and a faithful Complementary-MoA adaptation. Turkmen (2602.08003) already studies budgeted selection with higher-order errors. Its distinct remaining ground is protecting groups when calibration data is scarce.
3. KPES-3 was only a list of ingredients. Round 2 gave a concrete spec (below).
4. The scope is too big for 5 weeks. The minimum is HELM MMLU plus one LLMRouterBench setting. CulturalBench is optional: it has 1,227 Qs, not 1,696.
5. Coverage gains may not carry over to voted accuracy. Keep the two apart.
6. Fixes to E1: log the IPF residuals (top-8 residual 6e-6 is above tolerance but harmless) and use more bootstrap resamples. Say that "100%" means 36 bootstrapped sets per k. Persist the L-BFGS check. Change "pairwise analyses overstate" to "the pairwise max-ent model over-predicts". The IRT explanation is still a hypothesis.
7. The title is unsupported. Rename it around the pivot.

## KPES-3 spec (round 2)
- x_g(S) is the number of calibration questions in group g where every model in S fails.
- Shrink toward the pooled rate of the other groups, μ_{-g} (with a ½ pseudo-count), using τ = 2: a = x_g + ½ + τμ, b = n_g − x_g + ½ + τ(1−μ).
- Score: U_g = posterior mean + max(0, Beta_{0.90}(a, b) − mean). Minimise max_g U_g over |S| = k.
- Absent group: set U_g = 1 and break ties on observed groups. Main runs sample at least one item per group. Treat n_cal < |G| as a stress test.
- Search: local search with single swaps, started from top-k, global greedy and 3 random subsets, for at most 10 passes. Use k = 3 and 5 first. Claim no submodular guarantee.
- Ablations: empirical minimax; shrinkage with the posterior mean only; τ = 0; raw Clopper–Pearson minimax; full KPES-3. Use unequal n_g, because with equal n_g, CP or Wilson minimax ranks sets the same as the empirical minimax.
- Fix τ = 2 and q = 0.9. Test sensitivity at τ = 0 and τ = 10. Don't tune on a validation set whose labels aren't counted in the calibration budget.

## Results-to-claims matrix
- (a) Robust beats global but uncertainty adds nothing → claim that group objectives help. Drop uncertainty as the headline.
- (b) Uncertainty helps only at small n_cal → claim the scarce-calibration regime, and show the full curve.
- (c) Neither beats Greedy MI or Comp-MoA → the method headline is weak. Reframe the paper as an evaluation, or report the trade-off.
- (d) Coverage gains don't transfer to voted accuracy → claim oracle availability only.

## Run order
1. Freeze the protocol, then run the HELM E4 pilot (k = 3, 5).
2. Run E5 with the ablations over several n_cal values and splits.
3. Add Greedy MI and Comp-MoA.
4. Replicate on LLMRouterBench.
5. Keep E1 short: diagnostics, one IRT comparison, one check by subject.
6. Report voted accuracy and paired bootstrap results.
