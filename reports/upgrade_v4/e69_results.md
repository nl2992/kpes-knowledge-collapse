# E69 results (run 2026-12-20; protocol e69_protocol.md frozen before running)

Code experiments/e69_diagnosis_intervention.py. Outputs e69_diagnosis_intervention.json (seeds 0 to 4, 300 scenarios) and e69_diagnosis_intervention_val.json (fresh seeds 10 to 14, 300 scenarios, rule v2 frozen after the first run).

## Mean test accuracy over scenarios (first run / validation)
KPES-guided v1 .793 / .794; v2 .796 / .796; calibration-accuracy selection .800 / .802; always expand .795 / .798; always aggregator .792 / .793; always joint .791 / .792; always coverage .770 / .769; status quo (base) .780 / .781; best single model .779 / .778; random .787 / .788; oracle .801 / .803.

## Criteria
E69-a (regret at least 20 percent below calibration-accuracy selection): not met. Regret reduction is negative (v1 first run -5.9 [-9.5, -4.1] as a ratio; v2 validation -6.1 [-12.7, -3.2]).
E69-b (at least +1 pp over the best fixed policy, always expand): not met. v2 minus always-expand +0.10 pp [-0.15, +0.36] first run, -0.12 [-0.54, +0.30] validation.
E69-c (within 0.5 pp of calibration-accuracy selection at a quarter of the calibration cost): v2 first run -0.37 pp [-0.47, -0.28], inside the margin; validation -0.61 pp [-0.90, -0.38], outside. Rule v2 was written after the first run, so the validation run is the primary test. Not met.
Gains that hold. v2 beats the status quo by +1.65 pp [+1.17, +2.19] (first run) and +1.58 pp [+1.16, +2.04] (validation), and random intervention by +0.90 [+0.68, +1.16] and +0.83 [+0.63, +1.08]. The first rule (v1), which maps selection omission to coverage selection, is worse than random-minus-nothing in HELM k=3 because coverage selection reduces accuracy there, in line with the coverage-retention reversal.

## Diagnostic association (Spearman, scenarios pooled per run)
Pool-absence share versus gain of pool expansion over the status quo: +0.17 / +0.18. Suppression share versus gain of weighted aggregation: -0.07 / -0.07. Selection-omission share versus gain of coverage selection: -0.51 / -0.47. A large selection-omission share signals that coverage selection will help less, not more.

## Tree branch
"No gain over the strongest deployable comparator." The diagnosis is not promoted as a selection method. It is reported as a cheap screen (one calibration evaluation instead of four) that avoids the harmful intervention and improves on the status quo, with the association results above as the diagnostic evidence.

Correction (ARIS round 4). The first run used test labels to rank members for plurality tie-breaks. All numbers were recomputed with calibration-only rankings. Changes are under 0.1 pp (v2 minus calibration-accuracy selection -0.37 [-0.48, -0.28] and -0.61 [-0.89, -0.37]; v2 minus status quo +1.67 and +1.64; v2 minus always expand +0.11 and -0.09). Criteria outcomes are unchanged. Cost 'one versus four' is a candidate-policy-evaluation proxy.
