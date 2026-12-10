# E39 verification pilot — INTERIM results (development data; protocol: e39_protocol.md)

Status: RUNNING. Only Falcon3-3B-Instruct (cross-family, non-member) is finished; granite-3.3-2b and Qwen2.5-1.5B pending. Numbers: `experiments/e39_analysis.json`. 1,500 random pairs (seed 0); 985 are single-correct (primary population); 277 of those are overridden by deployed R3p.

## Falcon3-3B-Instruct (5 passes/pair, 7,500 passes, prompts contain no vote information)
| Score | AUROC, single-correct pairs (n=985) | AUROC, overridden subset (n=277) |
|---|---|---|
| E31 stacker dp (reference, same sample) | .645 | — |
| V1 independent Yes/No | .516 | .524 |
| V2 blind pairwise (a0 first) | .486 | .454 |
| V3 counterbalanced pairwise | .499 | .473 |
| V5 independent re-solve (log p(a1) - log p(a0)) | .489 | .501 |

Incremental AUROC over dp (leave-language-out logistic, cluster-bootstrap 95% CI): dp+V1 +0.000 [-0.005, +0.006]; dp+V3 -0.003 [-0.006, -0.001]; dp+V5 -0.004 [-0.007, -0.0001]; dp+all three -0.008 [-0.016, +0.000]. Net gain per sampled pair (override when combined P>.5): .012-.024 vs .023 for dp>0 alone, i.e. no improvement.

Position bias is small (mean A-minus-B logit -0.16); mean Yes-No logit is -0.18 for a0 and -0.20 for a1, so no majority-preference signal.

## Reading (interim, honest)
Falcon3-3B carries no usable information about which of the two candidates is right: all four verifier scores are at chance, including independent re-solving. This verifier fails the protocol's decision rule (delta >= .03 with lower CI > 0). It is a weak, same-capability verifier on questions where three similar-size models split, so the result does not say verification is impossible; a 3B verifier cannot be expected to know what 3B members do not. Do not conclude about stronger verifiers: the 8B (4-bit) run is blocked on bitsandbytes, and any API verifier needs budget approval. Per the protocol, do not tune Falcon3 further. Wait for granite and Qwen2.5-1.5B; if neither passes, Branch D applies (stronger/different verifier or evidence source), and the stronger-verifier question needs a user decision on compute/budget.

## granite-3.3-2b-instruct (cross-family, non-member; interim, tick 10)
Primary population AUROC (985 single-correct pairs; dp .645): V1 .546, V2 .536, V3 .552, V5 .523; overridden subset (n=277): .514 / .485 / .517 / .478.
Incremental AUROC over dp (95% cluster-bootstrap CI): dp+V1 -0.003 [-0.009, +0.002]; dp+V3 -0.004 [-0.012, +0.004]; dp+V5 -0.003 [-0.006, -0.0001]; dp+all -0.002 [-0.012, +0.007]. Net gain per pair .019-.021 vs .023 (dp>0 alone).
Biases: strong position bias toward the second option (mean A-minus-B logit -1.74); mean Yes-No logit -0.20 for a0 vs -0.39 for a1 (slightly more reluctant to accept the challenger).
Verdict: fails the decision rule, same as Falcon3. Verifier scores are weakly above chance on their own (.52-.55) but add nothing to the stacker. Qwen2.5-1.5B (same-family contrast) was still scoring at the time of this tick; final analysis pending.

## Qwen2.5-1.5B-Instruct (same family as member Qwen2.5-3B; final) and overall verdict
AUROC primary (dp .645): V1 .548, V2 .538, V3 .545, V5 .576 (re-solve is its best); overridden subset .551 / .526 / .513 / .543. Incremental AUROC over dp: dp+V1 +0.000 [-0.008, +0.008]; dp+V3 -0.000 [-0.010, +0.009]; dp+V5 +0.006 [-0.008, +0.019]; dp+all -0.000 [-0.013, +0.014]. Net gain per pair .020-.031 vs .023 (dp>0). The .031 for dp+V3 (+0.7 pp of pairs) has no matching AUROC gain and the 1,500-pair sample cannot resolve it (SE of such a difference is of the order of 1 pp); do not read it as a finding. Bias: mean Yes-No -0.88 (a0) vs -0.96 (a1); mild A preference (+0.49).

**Overall (E39, 3 verifiers, 22,600 of 25,000 passes used, dev only): no verifier meets the frozen rule (incremental AUROC >= .03, lower CI > 0). Best point estimate +0.006 [-0.008, +0.019].** Cross-family (Falcon3, granite) is no better than same-family (Qwen2.5-1.5B). All verifiers are <= 3B and comparable to or weaker than the ensemble members, so this is evidence only about small verifiers. Branch D applies: stop tuning these verifiers. Untested alternatives: a stronger verifier (Llama-3.1-8B 4-bit needs bitsandbytes; API needs budget approval), evidence-grounded verification (V6), and composition changes. Ledger: smoke 100 + 3 x 7,500 = 22,600 passes; local GPU only; no API spend.
