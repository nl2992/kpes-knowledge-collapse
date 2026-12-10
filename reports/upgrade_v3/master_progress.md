# KPES upgrade v3 — master progress (live)

| WP | Item | Status | Notes |
|---|---|---|---|
| 1.1 | Current-state audit | IMPLEMENTED (partial) | table rows E01-E28 still to verify |
| 1.2 | Baseline repro + manifest | IMPLEMENTED (partial) | manifest written; label/ID alignment and split audit pending |
| 2.1 | Identification diagnostics (E38) | RUNNING | 691/558/20.3pp reproduced from e31_pairs.npz |
| 2.2 | Theory | NOT STARTED | |
| 3 | KPES-V code + pilot (E39) | NOT STARTED | |
| 4 | Composition selection | NOT STARTED | |
| 5 | Override policy/calibration | NOT STARTED | |
| 6 | Novelty audit + baselines | NOT STARTED | |
| 7 | Reliability / free-form | NOT STARTED | |
| 9 | Power + confirmation protocol | NOT STARTED | |
| 12 | Ablations | NOT STARTED | |
| 16 | Final review | NOT STARTED | |

## Log
- 2026-12-09 tick1: Reproduced E31 exactly (headroom 1,807=20.30pp; deployed 1,925 overrides, R=691, D=558, net +1.494pp; AUROC .649 over 4,327 single-correct pairs but only .555 over the 1,249 overridden pairs -> must prespecify AUROC population). Revert b2478b5 has no documented reason. Tests 38 pass. Audit started.
- 2026-12-09 tick2: Wrote immutable baseline manifest (84 hashed files, 10 HF snapshots, env, GPU 8GB). Integrity audit reproduced unchanged; simpleqa GT disagreement known/excluded. Missing/non-binary scores (4,327/6,910) still uncharacterised. Local models available: 8 (<=3B plus Llama-8B 4-bit).
