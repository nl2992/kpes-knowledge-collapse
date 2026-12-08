# E30 second prospective mixed-family test: result (2026-12-08)
Protocol: reports/e30_protocol.md (self-frozen before scoring; no external review). Data: INCLUDE-base-44, 12 new languages, 3,057 test items, 84 clusters; fit on E29 (2,500 items) plus E30 dev (1,743). Fixed ensemble Qwen2.5-3B, Phi-4-mini, SmolLM3. Numbers: experiments/e30_analysis.json.

| Contrast (macro-language accuracy, E30 test) | Estimate | 95% CI |
|---|---|---|
| Plurality minus best member (Qwen2.5-3B, .407) | +0.3 pp | [-1.7, +1.7] |
| R3p minus plurality (PRIMARY) | +1.8 pp | [-0.7, +3.0] |
| R3p minus best member | +2.1 pp | [-1.2, +3.9] |
| R4p minus plurality | +1.8 pp | identical to R3p |
| Pooled E29+E30, R3p minus plurality (declared secondary) | +1.5 pp | [+0.3, +2.7] |

R3p recovers 246 plurality errors and destroys 190; conditional suppression falls 7.2% (criterion 20%); lower-quartile accuracy +1.0 pp.

Verdict: primary NOT supported (point estimate passes +1 pp, lower bound -0.7 is below 0). Second consecutive prospective test with the same sign and a similar size (+1.3, +1.8). The pre-declared pooled estimate is +1.5 pp [+0.3, +2.7], a small positive effect on top of plurality in this mixed-family setting. It is secondary, pools two tests that each missed the primary rule, and sits below the frozen +2 pp bar over the best single model and the 20% suppression-reduction bar, so KPES-R does not meet the ensemble-success criteria. Defensible statement: a stacker gives about +1.5 pp over plurality for three-family ensembles on INCLUDE (small, consistent, individually unresolved); plurality itself is within 0.3 pp of the best member. Further data would tighten the interval but not change the size.
