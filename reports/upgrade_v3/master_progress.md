# KPES upgrade v3 — master progress (live)

| WP | Item | Status | Notes |
|---|---|---|---|
| 1.1 | Current-state audit | IMPLEMENTED (partial) | table rows E01-E28 still to verify |
| 1.2 | Baseline repro + manifest | IMPLEMENTED (partial) | manifest written; label/ID alignment and split audit pending |
| 2.1 | Identification diagnostics (E38) | PASSED (partial) | e38_diagnostics.py + report; capability/family/info-set splits pending |
| 2.2 | Theory | NOT STARTED | |
| 3 | KPES-V code + pilot (E39) | FAILED (small verifiers) | src/kpes/verification: candidates, prompts (V1/V2/V3/V5), cache, cost, policy; E39 pilot FAILED decision rule for 3 small verifiers (see verification_pilot.md) |
| 4 | Composition selection | IMPLEMENTED (small pool) | e43_composition.py: no headroom on 5-model INCLUDE pool; needs larger pool |
| 5 | Override policy/calibration | NOT STARTED | |
| 6 | Novelty audit + baselines | IMPLEMENTED (partial) | novelty_audit.md started; cost_matched_results.md has 4 same-cost methods; most baselines missing |
| 7 | Reliability / free-form | NOT STARTED | |
| 9 | Power + confirmation protocol | IMPLEMENTED (power prelim) | power_analysis.md written; protocol not started |
| 12 | Ablations | NOT STARTED | |
| 16 | Final review | NOT STARTED | |

## Log
- 2026-12-09 tick1: Reproduced E31 exactly (headroom 1,807=20.30pp; deployed 1,925 overrides, R=691, D=558, net +1.494pp; AUROC .649 over 4,327 single-correct pairs but only .555 over the 1,249 overridden pairs -> must prespecify AUROC population). Revert b2478b5 has no documented reason. Tests 38 pass. Audit started.
- 2026-12-09 tick2: Wrote immutable baseline manifest (84 hashed files, 10 HF snapshots, env, GPU 8GB). Integrity audit reproduced unchanged; simpleqa GT disagreement known/excluded. Missing/non-binary scores (4,327/6,910) still uncharacterised. Local models available: 8 (<=3B plus Llama-8B 4-bit).
- 2026-12-09 tick3: Added src/kpes/verification scaffold + 4 unit tests (full suite green). Verified pair-table alignment: rebuilt 6,546 Pairs from e31_pairs.npz via pooled df item_ids; recovery/destruction labels match stored ok0/ok1 for all 6,546 (0 mismatches). Next: E39 pilot scoring script (local logit verifiers, dev only, hard call cap) after a pilot protocol is frozen.
- 2026-12-09 tick4: Froze E39 protocol (reports/upgrade_v3/e39_protocol.md: 1,500 random pairs seed 0, verifiers Falcon3-3B / granite-3.3-2b / Qwen2.5-1.5B, 5 passes/pair, cap 25,000; decision rule fixed before scoring). Smoke test on 20 pairs OK (100 passes, finite, no degenerate outputs; counts toward ledger: total planned 22,600/25,000). Llama-8B 4-bit BLOCKED (bitsandbytes not installed; install needs approval). Full pilot launched in background -> e39_pilot.log; analysis script is next.
- 2026-12-09 tick5: E39 pilot still RUNNING (Falcon3-3B ~5,600/7,500 passes new; GPU 100%, 7.9 GB used). Wrote experiments/e39_analysis.py (primary single-correct AUROC, overridden-subset AUROC, leave-language-out incremental AUROC over dp with cluster-bootstrap CI, bias stats, net gain); untested on real output until a model finishes. No results yet.
- 2026-12-09 tick6: E39 Falcon3 ~6,800/7,500 new passes (slow on longer prompts; ~1,200 passes/10 min; expect >1 h for other two models). Wrote preliminary power analysis from dev data: paired sd .374, deff 1.07 (item clusters) / 1.21 (languages); N for 80% power: +2pp ~3,300, +1pp ~13,200 items -> the +1pp cost-matched contrast is the binding constraint.
- 2026-12-09 tick7: E39 Falcon3 at ~7,200/7,500 (final longest-prompt batches); not yet finished, analysis not run. Started novelty_audit.md (DFPE found: Findings of EACL 2026; LLMRouterBench paper not found by search; verification-gated-override novelty NOT established).
- 2026-12-09 tick8: Falcon3-3B pilot DONE; analysis ran. All verifier scores at chance (AUROC V1 .516, V2 .486, V3 .499, V5 .489 vs dp .645 on 985 single-correct pairs); incremental AUROC over dp +0.000 to -0.008 (no CI above 0). FAILS decision rule (interim: granite, Qwen2.5-1.5B pending). Wrote verification_pilot.md (interim).
- 2026-12-09 tick9: E38 diagnostics: partition only-plurality 2,520 / only-challenger 1,807 / neither 2,219 (both=0 by construction); deployed headroom captured 7.4% (target 15%); best retrospective dp-threshold net +1.56pp vs deployed +1.49; 9/30 languages net-negative; supporter counts do not separate recovered vs destroyed. granite pilot ~7,200/7,500.
- 2026-12-09 tick10: granite-3.3-2b pilot DONE and analysed: verifier AUROC .52-.55 alone (dp .645), incremental over dp -0.002 to -0.004, no CI above 0; strong position bias (B preferred). FAILS decision rule (as Falcon3). Qwen2.5-1.5B finishing (~7,200/7,500). Two of three small verifiers show no incremental information -> Branch D is likely; stronger verifier needs user decision (bitsandbytes install or API budget).
- 2026-12-09 tick11: Qwen2.5-1.5B done: V5 .576 alone, incremental +0.006 [-0.008,+0.019]. E39 final: all 3 small verifiers (Falcon3-3B, granite-2b, Qwen-1.5B) fail the frozen rule; Branch D. 22,600/25,000 passes used. DECISION NEEDED FROM USER: stronger verifier (install bitsandbytes for Llama-3.1-8B 4-bit, or approve an API budget) vs staying with diagnosis-led paper.
- 2026-12-09 tick12: No user answer yet on stronger verifier; continued non-verifier work. E40 feature expansion (CPU): competence gap, minority/plurality confidence, entropy, support add -0.001..0.000 AUROC over dp (CIs ~+/-0.003); all features -0.002 [-0.004,+0.001]. Cached-probability features are exhausted by dp.
- 2026-12-09 tick13: E43 composition (5-model INCLUDE pool, k=3, dev-fit, test eval): 4/5 selectors pick the same triple (test acc .528 plurality / .538 prob avg vs best single .515); aggregation-aware pick under plurality .536; all-10-triple range .503-.536. No selection headroom on this pool; no clustered CIs; larger pool (LLMRouterBench) needed.
- 2026-12-09 tick14: E44 same-cost comparison (8,900 items, paired cluster bootstrap): acc plurality 46.22, best single 45.64, prob avg 47.47, R3p 47.72. R3p-plurality +1.49 [+0.70,+2.31] (reproduces); R3p-prob_avg +0.25 [-0.20,+0.70] -> the +1pp cost-matched minimum NOT met on dev; most of the gain comes from calibrated prob averaging.
