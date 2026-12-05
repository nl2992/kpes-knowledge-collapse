# E14/E15 confirmatory results (frozen protocol v2, `reports/confirmatory_protocol_v2.md`)

Run 2026-12-04. 640 items (190 templates, 16 countries), five models, 12 presentations (4 cyclic rotations x 3 prompt formulations), 38,400 local forward passes, no API calls. Logit hashes: `experiments/blend/e14_logit_hashes.txt`, committed before the analysis. Primary decision intervals (H1 Q_rel, H2 difference, H3 D) are 97.5% template-cluster percentile intervals; all other reported intervals (decomposition, secondary thresholds, rotations, individual shares) are 95% (2,000 Poisson-bootstrap replicates, seed 20261206). Output: `experiments/e14_analysis.json`. Deviation D1 (token check recorded, not asserted; all 30,720 checks per model mismatch by design) is in `reports/protocol_deviations.md`. Qwen2.5-1.5B was scored with full logits and batch 8, the other four with `logits_to_keep=1` and batch 8 after an out-of-memory restart; on a 64-presentation Qwen3-1.7B check the two modes gave bit-identical logits (`experiments/e14_logits_keep_check.json`); Qwen2.5-1.5B is in neither frozen ensemble. The frozen abort-on-mismatch rule was waived (D1).

## H1 (top-k ensemble, reliable singletons): supported, narrowly
- 26 reliable singletons from 23 templates (gate: at least 20). Q_rel = .622, 97.5% CI [.513, .726]; lower bound > .50, so the rule is met by 1.3 points.
- Decomposition: reliable member itself wrong .074 [.048, .103]; correct member outvoted .548 [.442, .644]. Almost all of Q_rel is suppression proper.
- Secondary (not rescue, all labelled secondary): thresholds 9/3: 29 singletons, Q_rel .678 [.598, .770]; 11/5: 22 singletons, .606 [.534, .681]. Greedy ensemble, 10/4: 27 singletons, .617 [.511, .710]; greedy 11/5: .535 [.435, .618] (lower bound below .50). By rotation (secondary, 95%) the top-k estimate is .58-.65 and three of four rotation intervals include values below .50 (n is small).
- Incidental coverage, top-k (covered at P0, no reliable member): 123 items, plurality wrong in .673 [.632, .713] of presentations.

## H2 (acquired versus retained coverage): supported as a descriptive contrast
- Greedy-only items (G minus T, n = 26 items, 26 templates): share with a reliable greedy member .115 [.000, .240]. Retained items (G and T, n = 496): share with a reliable top-k member .788 [.744, .829]. Difference -.673 [-.787, -.525]; upper bound < 0.
- Reading: coverage that greedy selection adds is mostly not reliable answer production. Descriptive only, not a causal selector effect; n = 26 acquired items.

## H3 (US/UK tag in the tie-break among suppressed pairs): not supported
- 1,202 suppressed (item, presentation) pairs, all 16 countries supported, 0 bootstrap country drops. 847 pairs are wrong-consensus (D contribution zero by construction) and 355 are three-way ties.
- Winner US/UK share .222 [.169, .274]; member-wrong US/UK share .212 [.164, .260]; D = +.010 [-.010, +.029]. The lower bound is below 0, so H3 is not supported. By rotation D = +.010, +.017, -.005, +.021, all intervals include 0.
- Consequence: the prespecified contrast is not supported. It does not establish the explanation for the e12 excess (24.4% against 18.4%), which compared winners with a uniform-distractor benchmark, not with members' wrong answers.

## Claims allowed
- Reliable answer production is lost to plurality: when exactly one member reliably answers (>= 10/12 presentations) and the others are reliably wrong, plurality is wrong in 62% of presentations, 55 points of it with a correct member outvoted. Conditional on the frozen k = 3 ensembles and this five-model pool.
- Greedy coverage selection adds mostly unreliable coverage (about 12% of acquired items have a reliable member, against 79% for retained items).
- No evidence of a US/UK preference in the suppression tie-break; not a claim of absence (CI upper .029).
## Claims not allowed
- Anything about cultural homogenisation, cross-lingual behaviour or larger models. The margin on H1 is small (lower bound .513) and sensitive to the reliability thresholds on the greedy ensemble.

## H2 sensitivity (secondary, post-hoc, added after the mock review; `experiments/e14_h2_sensitivity.py`)
The review noted that acquired items are classified on presentation P0 and that H2 also compares different ensembles. Reliability was re-measured on the 11 presentations other than P0 (reliable = at least 10 of 11 correct), and with the same ensemble for both cohorts (97.5% intervals):
- mixed ensembles (as H2): acquired-minus-retained -.612 [-.735, -.458];
- greedy ensemble for both cohorts: acquired .115 vs retained .716, difference -.600 [-.723, -.445];
- top-k ensemble for both cohorts: acquired .038 vs retained .728, difference -.689 [-.771, -.569].
The H2 verdict does not depend on the P0 classification or on the choice of ensemble. It remains descriptive, with 26 acquired items.
