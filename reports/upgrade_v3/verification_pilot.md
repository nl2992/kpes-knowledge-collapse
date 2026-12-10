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

## Llama-3.1-8B-Instruct (4-bit; cross-family; Amendment 1; final for this verifier)
Same 1,500 pairs, 985 single-correct (primary), same prompts; last 292 of 7,500 passes scored at batch 2 (disclosed in e39_protocol.md).
AUROC alone, primary (dp .645): V1 .668, V2 .673, V3 .703, V5 .705; overridden subset (n=277): .637 / .613 / .674 / .654. Bias: mean Yes-No +1.46 (a0) vs +1.29 (a1), i.e. mild preference for the plurality answer; position bias -0.49.
Incremental AUROC over dp (leave-language-out logistic; 95% cluster-bootstrap CI): dp+V1 +0.050 [+0.022, +0.078]; dp+V3 +0.074 [+0.046, +0.100]; dp+V5 +0.069 [+0.037, +0.100]; **dp+all +0.083 [+0.053, +0.113] (AUROC .724)**. Net gain per sampled pair (override when combined P>.5, out-of-fold): .043-.059 vs .023 for dp>0 alone.
**This passes the frozen decision rule** (delta >= .03, lower CI > 0), the first verifier to do so; Branch A candidate, development data only.

### Mandatory caveat: is it the verifier, or just a stronger model? (cost-matching check, same 1,500 pairs)
Accuracy on these ensemble-disagreement pairs: plurality .372; Llama-8B alone (independent 4-option re-solve, V5 argmax) .427; Llama restricted to choosing between a0 and a1 .421; Falcon3-3B .260, Qwen2.5-1.5B .335; oracle (either candidate right) .657. The combined policy's accuracy is about .372 + .059 = .431 (net gain per pair .0587 above). So **the combined policy (~.431) is statistically indistinguishable from simply using Llama-8B alone on these items (.427)**: the large AUROC gain is plausibly the knowledge of a stronger model, not verification of minority answers. Note a single 8B 4-bit pass costs more than three 3B passes' worth of compute; the true cost-matched comparisons are (a) Llama-8B as the single model on all items, (b) the ensemble plus Llama as a 4th member under calibrated probability averaging, (c) the ensemble with a same-cost alternative. None done yet; these pairs are also a selected subset (ensemble disagreement), so the numbers above are not population accuracies.
Next (E45): score Llama-8B on all 8,900 INCLUDE dev items (same prompt as V5; cap 9,000 passes, local GPU) to compute the full-population single-model and 4th-member baselines before any claim. Until then: do not claim the verifier method works; claim only that a stronger local model carries information the 3B members' cached probabilities do not.

### Resolution of the confound (E45, full population)
Llama-8B alone reaches 49.55% on all 8,900 items vs 47.72% for the 3-member KPES-R (+1.83 pp [+0.35, +3.31]); see cost_matched_results.md. The E39 verifier gain is therefore explained by the stronger model's own knowledge: re-solving with Llama (V5) is just "use the stronger model", and combining it with the stacker is equivalent to adding a 4th, stronger member. **No evidence that verification of minority answers adds value beyond a stronger model.** The E39 decision rule was met mechanically, but the claim "KPES-V works" is NOT supported; the correct reading is Branch D/G: the useful signal in this pool is model strength, not identification of recoverable minority answers.
