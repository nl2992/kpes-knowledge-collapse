# Claims audit: overnight sprint (2026-12-08)

| claim (where) | evidence | status |
|---|---|---|
| KPES-R beats best single by >= 2 pp on a held-out population | INCLUDE test: +0.3 pp [-3.5, +3.5] (experiments/e24_analysis.json) | NOT supported; reported as negative (App. kpesr) |
| KPES-R beats strongest matched-cost baseline by >= 1 pp | -0.7 pp [-3.6, +2.2] vs plurality | NOT supported |
| KPES-R reduces conditional suppression by >= 20% | +3.8% (54 recovered, 61 destroyed) | NOT supported |
| Lower-quartile accuracy non-inferior | +1.2 pp vs plurality | met, but not informative alone |
| Two independent populations | one scored (INCLUDE); BLEnD retrospective | NOT met |
| Corrected-scoring BLEnD: ensemble beats best single | plurality +2.3 pp; R3p +2.9 [+1.6,+4.2]; retrospective (test inspected) | supported as retrospective only; paper says so |
| Three-model plurality beats same-model self-ensembles at matched cost | E25, 640 items: .661 vs .573-.648; best two not significantly lower | descriptive, retrospective |
| Specialist-aware stacking beats group competence | BLEnD +1.4 pp retrospective; INCLUDE -2.6 pp for group competence vs plurality while R3p -0.7 (so R3p > group competence by +1.9 pp, CI not computed) | mixed; not claimed in the paper |
| DFPE, LENS, CAAF, Agreement-Before-Diversity comparisons | not implemented | open; paper says comparison is open |

Deviations: (1) planned pre-test Codex freeze review did not complete (hung); post-hoc review in review-stage/E24_POSTHOC_REVIEW.md if it completes. (2) INCLUDE-2.0 not located; original INCLUDE used. (3) Family holdout not run. (4) R5 (verification cascade) not run. (5) No GPU rotation-robustness subset on INCLUDE.

Verdict: the sprint did not produce a successful ensemble method. The paper's honest positioning is the diagnosis (availability, suppression) plus corrected-scoring and held-out negative results for recovery methods. Do not describe KPES-R as an ensemble contribution.

Post-hoc Codex review (review-stage/E24_POSTHOC_REVIEW.md): all paper numbers match the JSON files; no test-to-fitting leakage or probability/candidate misalignment. Disclosed defects: (a) R4/R4p gate: temperatures and group competence are fitted on all calibration labels before the cross-fit used to choose tau (internal calibration leakage, no test leakage); (b) e24_analysis.py pass/fail used the 97.5% intervals while e24_protocol.md says 95%: the stricter test was used, no criterion changes, the paper quotes 95%; (c) recovery counts are versus plurality (paper wording fixed).

## Addendum 2026-12-08 (open-items loop)
- Appendix paragraph 'Composition sensitivity and simple baselines': numbers from experiments/e27_subsets.json (INCLUDE r3p-plurality +3.9 [1.6,5.9] and +3.0 [0.2,4.4] for the two Qwen2.5+Phi+SmolLM3 subsets; frozen subset +0.3 reported; CI excludes 0 in 2/10 on INCLUDE and 2/10 on BLEnD) and e28_baselines.json. Labelled post hoc; no claim of a KPES-R success. E28 methods are generic stand-ins, not DFPE/LENS/CAAF.
- Licences verified 2026-12-08 (reports/responsible_nlp_checklist.md). E16 v2 failed the per-country gate; not in paper beyond the limitation.
