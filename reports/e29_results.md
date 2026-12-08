# E29 prospective mixed-family test: result (2026-12-08)
Protocol: reports/e29_protocol.md (self-frozen before scoring; no external review, user waived). Data: INCLUDE-base-44, 10 new languages, 1,528 test items, 83 clusters. Numbers: experiments/e29_analysis.json.

Ensemble (chosen on dev): Qwen2.5-3B (dev .487), Phi-4-mini (.419), SmolLM3 (.420). It coincides with the top-k accuracy ensemble, so the control is the same ensemble and gives no separate evidence.

| Contrast (macro-language accuracy, test) | Estimate | 95% CI |
|---|---|---|
| Plurality minus best single (Qwen2.5-3B, .454) | +0.4 pp | [-1.0, +2.9] |
| R3p minus plurality (PRIMARY) | +1.3 pp | [-0.3, +2.9] |
| R3p minus best single | +1.8 pp | [-0.3, +4.8] |
| R4p minus plurality | +1.3 pp | [-0.3, +2.9] (identical to R3p) |

R3p recovers 94 plurality errors and destroys 73; conditional suppression falls 5.8% (criterion was 20%); lower-quartile accuracy +0.5 pp.

Verdict: primary NOT supported (rule: lower bound above 0 and point estimate at least +1 pp; the point estimate passes, the bound is -0.3). The direction matches the E27 post hoc lead and the shrunken size (+1.3 against +3 to +4) is what a winner's-curse selection predicts, but the interval includes zero, so the mixed-family lead is not confirmed. With one ensemble and 83 clusters the test could not resolve effects under about 2 pp. No retuning was done. A second prospective cycle on more items would be needed to settle it; as it stands the paper may say only that a prospective test gave a positive but unresolved gain.
