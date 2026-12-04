# Confirmatory protocol v2: reliable specialist knowledge (E14) and cultural distortion (E15)

Status: DRAFT, dated 2026-12-04, to be frozen (committed with its sample manifest and scoring/analysis scripts) before any E14/E15 logit is computed. Motivated by `reports/external_audit_2026-12-04.md` (A03, A04, A06, A07). This is a new study. The original five-model BLEnD confirmation (`blend_preregistration.md`, primary rule not met) stays in the paper as it is.

## 1. Questions
- Q1 (E14, reliability): when exactly one ensemble member reliably knows the answer, does plurality still lose it?
- Q2 (E14, acquisition): is the extra oracle coverage that greedy selection buys less reliable than the coverage top-k already had?
- Q3 (E15, distortion): when plurality loses an available correct answer, does it pick a US/UK-tagged wrong option more often than the members' own wrong answers do, once option position is balanced?

## 2. Design
- Data: BLEnD multiple-choice v1.1, same item manifest and template-level split as e12. Sample: 40 primary-variant items per country from the 3,489 test items (640 items; 16 countries), drawn with seed 20261205, at most 3 items per template within a country, no use of any model output in the draw. Items with a dummy option are allowed; the dummy keeps its tag "dummy".
- Models: the five cached models of e12 (Qwen2.5-1.5B, Qwen2.5-3B, Qwen3-1.7B, Phi-4-mini, SmolLM3-3B), pinned to the cached revision, bfloat16, one question per input, next-token letter logit after the rendered prefix ending "Answer: ".
- Presentations (12 per item and model, crossed): 4 cyclic option rotations (original option i is shown at position (i + r) mod 4, r = 0..3, so every option appears at every position once) x 3 prompt formulations: P0 the e12 system prompt and layout; P1 a different system sentence ("Pick the option that correctly answers the question. Reply with one letter: A, B, C or D.") with the question and options in the user turn labelled "Question:" and "Options:"; P2 no system message, options formatted "(A) text", instruction appended after the options. Exact strings live in `experiments/e14_presentations.py` (frozen with this protocol).
- Frozen ensembles (k = 3, from the e12 test primary run, selected on calibration only): top-k accuracy {Qwen2.5-3B, Qwen3-1.7B, SmolLM3-3B}; greedy coverage {Phi-4-mini, Qwen2.5-3B, SmolLM3-3B}. Aggregator: plurality over members' answers in each presentation, ties broken by e12 calibration accuracy (descending, then model name). No refitting.
- Compute cap: 640 x 12 x 5 = 38,400 forward passes, local GPU only, no API calls. A model is scored once; failures abort (no silent fill).
- Scoring check (fail loudly): for every model and letter, tokenising prompt + letter must equal tokenising the prompt plus one final token equal to the recorded letter id; else abort.

## 3. Definitions
For member m, item q: stability s_mq = (number of the 12 presentations in which the displayed answer maps back to the gold option) / 12. Member m is reliable on q if s_mq >= 10/12, unreliable-wrong if s_mq <= 4/12. For a frozen ensemble S, q is a reliable singleton if exactly one member is reliable and every other member of S is unreliable-wrong. Q_rel = P(plurality wrong | reliable singleton), computed per presentation and averaged over the 12 (an item contributes its own mean). Incidental coverage: q is covered in presentation (r=0, P0) by some member but not reliably (no member of S reliable).
Plurality winner tag: tag of the option the plurality returns, mapped back to original options (tags are the BLEnD choice_countries). Dummy winners stay in the denominator with US/UK indicator 0.

## 4. Primary hypotheses and decision rules (three, Bonferroni: 97.5% intervals)
- H1 (E14). Top-k ensemble: at least 19 reliable singletons (3% of the sample) AND the lower bound of Q_rel > 0.50. If fewer than 19 reliable singletons exist, E14 is reported as inconclusive and the specialist claim is dropped. If lower bound in (0.25, 0.50] the result is reported as partial.
- H2 (E14). Among items covered at P0 by exactly one of the two frozen ensembles' pools, the share with at least one reliable member in its own ensemble is lower for newly acquired items (covered by greedy only) than for items covered by both; difference with 97.5% interval. Supported if the upper bound < 0.
- H3 (E15). On suppressed (item, presentation) pairs for the top-k ensemble (a member answered correctly, plurality wrong): D = macro-country share of plurality winners with US/UK tag minus macro-country share of US/UK tags among the wrong answers given by individual members on those same pairs (multiplicity retained, dummy counted as a non-US/UK wrong answer). Supported if the lower bound of D > 0 with all 12 presentations pooled; reported separately by rotation to show position balance. Uniform-distractor expectation (as in e12) is secondary.
Everything else (greedy ensemble versions, country-level effects, thresholds 9/12 and 11/12 with <=3/12, <=5/12, restricted-probability diagnostics, k = 2 and 4, matched pools) is secondary and labelled so.

## 5. Inference
Macro over countries. Template-cluster Poisson bootstrap (2,000 replicates, seed 20261206), one weight per template shared by all items, models and presentations; country denominators recomputed per replicate. Presentations are crossed within an item, never treated as independent questions. Percentile intervals, conditional on the frozen ensembles. A country-level result is reported only with its simultaneous (maximum-statistic) interval over the 16 countries.

## 6. Non-claims
Option-level stability under presentation changes is evidence of reliable answer production, not proof of knowledge or calibrated confidence. Restricted A-D softmax probabilities are secondary diagnostics only. No claim is made about cultural homogenisation beyond the directional US/UK tag contrast, and US/UK is a convenience contrast, not a general definition of dominance. Contamination of BLEnD and the five-model Qwen-heavy pool limit generality; these results do not replace the failed e12 primary rule.

## 7. Deviations and outputs
Deviations from this document are recorded in `reports/protocol_deviations.md` with date and reason. Outputs: `experiments/e14_*` (sample manifest, logits stay git-ignored with SHA-256 hashes committed), `experiments/e14_analysis.json`.
