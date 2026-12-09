# Reframe (2026-12-09): the problem, and the claim -> file -> number table
## Problem statement
Ensembles of heterogeneous LLMs are meant to retain knowledge any single model loses. Our evidence says availability is only part of the loss: much of the knowledge an ensemble fails to express is present in a member (suppression), but the signals we tested (answers, calibrated probabilities, competence, agreement, error dependence) separate recoverable minority answers from harmful overrides only modestly (AUROC about 0.65; 0.55 over overrides actually made), so realised gains are small compared with a 20-point oracle headroom (INCLUDE). Scope: the tested estimators and signals in our pools; small open models for identification, frontier pools for decomposition; development data except E37; this is not a proof that no gate or signal can work, and verification-style extra inference is untested.
## Why existing work does not settle it (gap in what is measured; method details read from abstracts only; our baselines are stand-ins)
- Selection papers (complementary agents, fingerprint/diversity selection, information-theoretic selection) optimise availability and report ensemble accuracy, which mixes availability with identification; none splits error into unavailability and suppression.
- Competence weighting, confidence/agreement fusion (CAAF abstract: self-reported confidence and cross-model agreement) and higher-order statistics (OW/ISP abstract) use signal classes we test (answers, calibrated confidence, competence, agreement, dependence); we do not evaluate those methods themselves.
- Kim 2607.20768: size-3 majority voting beats the strongest member in 9.95/4.68/0.61% of ensembles (MMLU-Pro/TruthfulQA/MuSiQue): consistent with plurality about equal to best single (here +0.3 pp [-1.7,+1.7] macro, E30).
- Kim 2610.18786 decomposes candidate value, diversity and aggregation; does not separate unavailable from suppressed errors.
## Claim table (m = micro over items, M = macro over languages/countries)
| Claim | File | Number |
|---|---|---|
| suppression share of top-k plurality error at k=8 | existing results (HELM, small LRB, frontier LRB; CulturalBench) | 63%, 58%, 39%; 56-82% |
| items with a competing candidate / challenger right and plurality wrong / plurality right and challenger wrong (8,900 INCLUDE items, 30 languages, E24+E29+E30, 3-model fixed ensemble) | experiments/e31_pairs.npz | 6,546 / 1,807 / 2,520 |
| pair-oracle headroom (m) | e31_pairs.npz: sum(ok1>ok0)/8900 | +20.3 pp |
| deployed R3p leave-languages-out: recovered / destroyed / net (m) | e31_pairs.npz (dp>0); e32_rc_include.json | 691 / 558 / +1.49 pp (fold mean +1.57) |
| recovery-vs-destruction AUROC pooled: score dp / logistic 20 feat / boosting | e31_diagnosis.json | .649 / .648 / .643 |
| same with dependence features and separate pR,pD (INCLUDE; BLEnD) | e32_rc_include.json, e32_rc_blend.json | .650-.650 (RC-2/RC-4); .644 BLEnD; gain +1.46 / +0.33 pp (m) |
| BLEnD deployed R3p gain (m, 5,081 items, 16 countries) | e32_rc_blend.json | +0.41 pp |
| calibrated prob. average gain (m, leave-groups-out) INCLUDE / BLEnD | e36_baselines_*.json | +1.30 / +0.67 pp |
| certification: fraction certified, test gain certified vs R3p (m, dev) | e35_certify.json | 97.7%; +1.44 vs +1.51 pp; 0 violations in 300 |
| E37 three checkpoints new to the fit (granite, Falcon3, SmolLM2; two new families) (M): plurality / KPES-RC / prob avg; prob avg minus plurality | e37_analysis.json | .3475 / .3475 (no threshold certified) / .3684; +2.1 pp [+0.1,+3.1] |
| E37 original three (M): plurality / KPES-RC / prob avg; KPES-RC minus plurality; prob avg minus plurality | e37_analysis.json | .4413 / .4452 / .4385; +0.4 [-0.4,+0.5]; -0.3 [-1.3,+1.6] |
| E37 pooled prob avg minus plurality (inverse variance, derived) | e37_results.md | about +0.9 pp [-0.2,+1.9] |
Metric labels: E31/E32/E36/E35 are micro (all test items pooled); E29/E30/E37 are macro-language. Do not mix.

Corrections after the zero-context audit (review-stage/REFRAME_AUDIT.md): 20 features not 18; AUROC computed over the 4,327 pairs where exactly one of plurality/challenger is right (deployed 1,249 overrides: .55); boosted .64; fold range .61-.67; E31 +1.5 pooled vs +1.57 fold mean, E32/E36 numbers are fold means, E35 means over 300 splits; U is three new checkpoints (SmolLM2 shares a family with SmolLM3); certificate 'no threshold certified', normal-approximation heuristic not a guarantee; E37 pool is an approximate independence-based pool; 'nothing observable' and 'unless a new signal' removed as overclaims.
