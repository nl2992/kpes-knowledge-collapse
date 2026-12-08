# KPES-R retention-aware ensemble: results (overnight sprint, 2026-12-08)

## Verdict so far
The frozen method failed its held-out test. On INCLUDE (8 languages, 1,031 test items, 76 clusters), the primary method r3p_specialist (probability-aware specialist stacker, top-k k=3, fit on dev) is +0.3 pp over the best single model (Qwen2.5-3B) with a 95% interval of [-3.5, +3.5], and -0.7 pp [-3.6, +2.2] against the strongest baseline (plurality). It recovers 54 suppressed answers and destroys 61; suppression rises by 3.8% instead of falling by 20%. The secondary gate r4p_gate is +1.0 pp [-2.5, +3.5] over best single and +0.0 pp over plurality (28 recovered, 28 destroyed). Lower-quartile language accuracy is non-inferior (+1.2 pp). Criteria passed: 1 of 4 on this population (non-inferiority only); none of the three gain criteria.

| frozen criterion (reports/overnight_protocol.md) | INCLUDE test result | pass |
|---|---|---|
| r3p >= +2 pp over best single, positive CI | +0.3 pp [-3.5, +3.5] | no |
| r3p >= +1 pp over strongest baseline (plurality), positive CI | -0.7 pp [-3.6, +2.2] | no |
| conditional suppression reduced by >= 20% | -3.8% | no |
| lower-quartile accuracy within 1 pp of plurality | +1.2 pp | yes |
| >= 2 independent benchmark populations | 1 population scored (INCLUDE); BLEnD is retrospective | no |
| cost matched | same 3 member calls | yes |

Test was scored once, after the freeze (reports/e24_protocol.md addendum). Deviation: the planned pre-test Codex review of the freeze hung and was not retried; a post-hoc review is listed in the progress log.

## Other methods on INCLUDE test (macro-language accuracy, difference to plurality, 95%)
group_competence -2.6 pp [-4.7, +1.9]; family_balanced -1.8 pp [-4.0, +0.4]; r2_prob_average -1.6 pp [-4.6, +1.0]; r3 (code only) -0.9 pp; r4 (code only) -0.5 pp; best single -1.0 pp [-2.8, +1.1]; dawid_skene and stacked equal plurality. Nothing beats plurality.

## Retrospective evidence (not confirmatory)
- BLEnD with corrected scoring (E23: all 5,081 items, E14-S convention, 0/20,324 token mismatches per model; fit on manifest calibration, evaluated on the already inspected test split, k=3): plurality +2.3 pp over best single (SmolLM3); r3p +2.9 pp [+1.6, +4.2]; r2 +2.9 pp; group competence +1.6 pp; r3p over group competence +1.4 pp. Experiments/e23_reanalysis_blend_k3.json. This contradicts the old-scoring E12 equivalence conclusion in direction (ensembles do beat the best single under corrected scoring) and is itself retrospective.
- E20 cached pools (development splits): LRB flagship, no method beats the best single by more than +0.5 pp; HELM MMLU topk@k5 r4_gate +1.5 pp over best single and +0.16 pp over group competence; CulturalBench r3/r4 about equal to stacker/competence.
- Aggregator label experiment (E19, BLEnD): reliability weighting did not beat competence weighting.

## What this means for the paper
The ensemble-success condition is not met by KPES-R: the one prospectively frozen, held-out evaluation failed, and the paper must report it as a negative result. The supportable positive statements are retrospective: coverage is available (unavailability analysis), suppression is large, small-model ensembles beat the best single on LRB-small and corrected-scoring BLEnD, and specialist-aware stacking recovers more suppressed answers than competence weighting on BLEnD but not on INCLUDE. A new prospective cycle needs a new idea (not tuned on INCLUDE test) and new languages; nothing in the dev data predicts that probability-based stacking will help.
