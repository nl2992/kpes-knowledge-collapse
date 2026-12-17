# Status (2026-12-16) - supersedes the "Repo state" and "Next ticks" notes below

- HEAD 2b1f0af (E62/E63 and paper update), not pushed. The restructure, number corrections, E64 bound, E61 analysis and report refreshes are committed on local branch submission-2026-12, not pushed. main has diverged from origin/main; how that branch reaches the remote is undecided.
- Manuscript: restructured and retitled; main text and appendix numbers checked against result files (generated tables excepted); several errors fixed (see revision_todos T8).
- E61 permutation extension: finished and analysed once; robustness bound not met (e61_results.md).
- Open and blocked on the user: pushing the branch, B2 human annotation. (B3 DFPE reimplementation done 2026-12-16, see e66_results.md.)

---

# Current-state audit (WP1.1) — PARTIAL, started 2026-12-09 (loop tick 1)

Status: first pass. Rows marked "to verify" are taken from existing reports, not yet re-derived.

## Repo state
- HEAD b2478b5 "Restore pre-reframe paper" (restores main.tex/references.bib from 669f05d). The commit message gives no reason. Reframed version lives at cb29003 (identification-led). **Reason for revert: not documented in any commit or report found so far; do not assume.** Ask the user / search review-stage/ in a later tick.
- Tests: 38 passed in one run; an earlier run showed 1 failure (`test_trailing_space_prefix_merges_letter_token`, missing `transformers` in one interpreter). Environment-dependent; record in baseline manifest.
- Directory is a git repo; ACL-27 parent is not.

## Reproduced this tick (CPU, from tracked `experiments/e31_pairs.npz`, N=8,900)
| Quantity | Reported | Reproduced |
|---|---|---|
| Items with challenger right & plurality wrong (oracle headroom) | 1,807 = +20.3 pp | 1,807 = +20.30 pp |
| Plurality right & challenger wrong | 2,520 | 2,520 |
| Deployed R3p overrides / recovered / destroyed | 1,925 / 691 / 558 | 1,925 / 691 / 558, net +1.494 pp |
| Always-override net | -8.0 pp | -8.01 pp |
| AUROC of dp over the 4,327 single-correct pairs | .649 | .6489 (logistic .648, boosting .643) |
| **AUROC among the 1,249 pairs actually overridden** | (reframe audit says .55) | **.555** |

Caveat for the paper and for KPES-V: the .65 AUROC is over all single-correct pairs, a population easier than the one the policy acts on. The decision-relevant AUROC is ~.55 over deployed overrides. Success-criterion "R-D AUROC 0.72" must be defined on one prespecified population (use deployed-override or all-disagreement; decide before pilot). Also the "headroom" is a best-single-challenger oracle on a 3-model fixed ensemble.

## Experiment table (first pass; limits/infra to be completed)
| Exp | Question | Result (from reports) | Supports final paper? | More work? |
|---|---|---|---|---|
| E24/E29/E30 | INCLUDE/BLEnD stacker, macro-language | pooled dev data for E31; plurality ≈ best single (+0.3 pp [-1.7,1.7]) | Yes (diagnosis) | no |
| E31 | Can recovery be separated from destruction? | AUROC .65 for score, logistic, GBM; net +1.5 pp; decision rule (AUROC≥.70) not met | Yes (mechanism) | Extend with verifier features only |
| E32 | RC with dependence features | AUROC ~.65; +1.46 INCLUDE / +0.33 BLEnD (m) | Appendix | no |
| E35 | Certification of threshold | 97.7% certified, 0 violations/300 splits (dev) | Appendix | reuse for fit/certify split |
| E36 | Baselines (prob avg) | +1.30 INCLUDE / +0.67 BLEnD (m) | Yes (baseline) | reuse |
| E37 | Frozen confirmation of KPES-RC | success rule NOT met; U: RC=plurality (+0 pp), prob avg +2.1 [+0.1,+3.1]; S: +0.4 [-0.4,+0.5]; power ~2.5 pp MDE | Yes, as negative/limitation | **Set already opened: cannot be reused as confirmation** |
| E01–E23, E25–E28 | availability/suppression decomposition, reliability, retention | to verify | to verify | to verify |

## Contaminated (inspected) data — cannot serve as confirmation
INCLUDE E24+E29+E30 test sets (all inspected); E37's 9 INCLUDE languages (opened, rule failed); BLEnD, HELM MMLU, LLMRouterBench, CulturalBench (used for development/diagnostics repeatedly). A new benchmark family is required for confirmation.

## Next ticks
1. Baseline manifest (SHA, data hashes, model revisions, env) — `reports/upgrade_v3/baseline_manifest.json`.
2. Finish audit table for E01–E28; ID/label alignment checks; HF cache + GPU inventory.
3. Scope the E39 verification pilot: which cached items, which verifier models are local, compute budget (no API spend without approval).

## Baseline manifest + integrity (tick 2)
- `scripts/build_baseline_manifest.py` writes `reports/upgrade_v3/baseline_manifest.json` (refuses to overwrite). Contents: git HEAD, python/package versions (numpy 2.4.2, scikit-learn 1.6.1, torch 2.6.0+cu124, transformers 4.57.1 in this interpreter), GPU (RTX 4060 Laptop, 8 GB), HF snapshot revisions for 10 cached repos, SHA-256 of 84 tracked processed data/experiment summary files. `data/raw` (8.3 GB) is NOT hashed; hash per benchmark before confirmation. HEAD recorded is the audit commit 8a369c7 (parent of the manifest commit).
- Compute: single 8 GB GPU, 56 GB free disk. Cached local models: Qwen2.5-1.5B/3B, Qwen3-1.7B, Phi-4-mini, SmolLM2-1.7B, SmolLM3-3B, granite-3.3-2b, Falcon3-3B, Llama-3.1-8B (4-bit). Cached datasets: INCLUDE-base-44, Global-MMLU-Lite, CulturalBench, LLMRouterBench, PPE-GPQA / PPE-MMLU-Pro best-of-K, MMLU-Redux 2.0. No MuSiQue / BLEnD in HF cache.
- Re-ran `scripts/data_integrity_audit.py`: output matches tracked `reports/data_integrity_audit.json` (700 pairs; 0 duplicate ids). Flags: simpleqa/test ground-truth disagreement on all 4,326 items (already excluded; legacy_with_simpleqa), mbpp/test 1 ground-truth disagreement, arenahard and hle/test 1 query-text disagreement each. 4,327 missing and 6,910 non-binary scores across pairs: characterised 2026-12-11 (see the section at the end of this file): outside the data used.
- The earlier single test failure was a missing `transformers` in a different interpreter; in this one it is installed.

## Second pass: E01-E30 rows (tick 38; from reports/final_claims_register.md and result reports; numbers NOT independently re-derived except where stated in the first-pass table)
| Exp | Scientific question | Current result (as registered) | Statistical support / limits | Reusable infra | Supports final paper? | More work? |
|---|---|---|---|---|---|---|
| E01/E01b | Higher-order dependence of member errors (IRT, max-entropy) | Joint failure between pairwise max-entropy and 1-factor IRT predictions (C10) | MMLU only | irt.py, dependence.py | Appendix | No |
| E02/E04/E05 | Coverage-based selection vs voting, held-out groups | Greedy coverage raises worst-subject oracle coverage on MMLU, lowers voted accuracy (C2); not replicated on LRB/CulturalBench | MMLU pools; optimism checks in E04 | select/, shared_ci_e02_e05.* | Yes (motivation) | No |
| E07/E08 | CulturalBench pools; aggregation/suppression share | Suppression 63/58/39% (HELM, LRB small, LRB flagship) at k=8, 82% CulturalBench (C1); aggregators recover 38-41% (C3) | cached outputs; SimpleQA excluded (grader letters in records) | aggregate.py, decompose.py | Yes (diagnosis core) | No |
| E09 | Cost, capability, normalisation audits | Cheaper-model ensembles beat best affordable single by 0.8 / 3.9 pts at 0.1x / 0.5x gpt-5 cost, trail by 7.0 at 1x (C4); capability imbalance inflates but does not create suppression (C9) | flagship pool, 5 splits; different inference protocols on CulturalBench | e09_* scripts | Yes | Cost-matched story partly superseded by E44/E45 |
| E10/E11 | Option-permutation scoring audit; code suppression AST audit | Scoring audit; code suppression not execution-verified | no hidden tests; sandbox absent | scoring_audit.md | Limitation | Sandbox only if Docker available |
| E12/E14 | BLEnD preregistered reversal; reliable singletons under option rotation | Reversal rule not met, accuracy equivalent within +-2 pts (C5); reliable singletons: plurality wrong on .622 [.513,.726], passes by 1.3 pts (C6, fragile) | 5 small models, k=3; check-passing rescoring weakens top-k bound to .489 | e14_presentations.py | Yes but fragile | WP7.1 replication with more singletons |
| E16 | Short-answer multilingual pilot | pilot/protocol only (reports/e16_*) | not a full run | e16_pilot.py, e16_v2.py | Not yet | WP7.2 free-form arm (needs approval for any new generation volume) |
| E17/E18 | Kim diagnostic; matched-capability comparison | HELM MMLU pooled pairwise agreement on jointly wrong answers 0.6189 [0.6129, 0.6253] (paper: 61.9% [61.3, 62.5]); LRB small 0.318, flagship 0.251 | VERIFIED 2026-12-11: scripts re-run (111 s / 27 s), regenerated JSON identical to the tracked files (no git diff) | e17/e18 scripts | Related-work comparison | No |
| E19 | Retention-aware (reliability-weighted) aggregator on BLEnD | topk: reliability minus competence -2.7 pp [-6.7,+1.1]; primary criterion not supported | 3,489 test items | e19_agg_*.py | Appendix (negative) | No |
| E20/E23 | Retention development, natural-protocol reanalysis | scripts re-run clean (54 s / 10 s); e23 BLEnD k=3 blend regenerated identical | VERIFIED for e23 and the LRB-flagship e20 JSON (identical); e20_culturalbench.json and e20_helm_mmlu.json reproduce exactly when re-run with the seed count they were produced with: CulturalBench `--seeds 2`, HELM MMLU `--seeds 3` (found by trial; seed counts 1, 2, 4 and the default 5 give different counts, up to 14.7 in recovered/destroyed). Seed counts were not recorded with the files; not cited by the paper | e23_reanalysis.py (data loader reused by E31+) | Infrastructure | No |
| E24/E29/E30 | INCLUDE prospective tests with mixed-family 3-model ensemble | E29: R3p minus plurality +1.3 pp [-0.3, +2.9] (primary, not significant); plurality minus best single +0.4 [-1.0,+2.9] | macro-language, 83 clusters, self-frozen protocol | e24/e29/e30 score+analysis | Yes (negative/null) | No; sets now contaminated |
| E25-E28 | Controls, figure, subsets, baselines | E25 self-ensemble controls, E26 recovery/destruction counts, E27 family-holdout subsets, E28 generic baselines (not faithful DFPE/LENS/CAAF) | VERIFIED 2026-12-11: all four scripts re-run (3-14 s), regenerated JSON identical to tracked (the only diff was a figure PDF timestamp, reverted) | e25-e28 scripts | Appendix controls | No |
Rows marked "to verify" were not read in this pass. 2026-12-11: E17/E18/E20/E23/E25-E28 rows now verified by re-running their scripts (identical outputs); this checks reproducibility from cached data, not the underlying scientific validity.

## Missing / non-binary scores characterised (2026-12-11)
Source: `reports/data_integrity_audit.json` (700 model-dataset pairs) plus a direct check of the records the loader actually keeps (`load_llmrouterbench`, UTF-8).
- **4,327 missing scores = 4,326 in simpleqa/test (15 models) + 1 in mbpp/test.** SimpleQA stores the grader's verdict letter in `prediction`, so the protocol excludes it from the flagship pool (`exclude_datasets=("simpleqa",)`), and it has 15 < 20 models so the small pool never loads it. Only the legacy `llmrouterbench_flagship_simpleqa` pool (kept for the record) would see the 4,326 and the loader would treat them as wrong. The single mbpp missing score is inside the small pool (20 models, 14,041 items) and is counted as wrong by design (`missing = wrong`): 1 of 280,820 model-item cells, immaterial.
- **6,910 non-binary scores = all in the four arenahard variants** (arenahard 3,457; math 1,157; coding 1,103; creative writing 1,054; arenahard/test 139). The loader skips any dataset whose scores are not 0/1, so none is loaded.
- Direct check of loaded data: small pool 20 models / 14,041 items / 18 datasets: 1 missing, 0 non-binary; flagship 12 models / 6,992 items / 7 datasets: 0 missing, 0 non-binary; no simpleqa or arenahard dataset is loaded in either.
- **Conclusion:** the missing and non-binary scores lie outside the data used by E01-E37 and the paper's LRB pools (one immaterial mbpp cell excepted). E48/E49 do not use LRB.
