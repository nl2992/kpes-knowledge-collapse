# Designs for the remaining audit items (not run; each needs a frozen protocol and a Codex review before any model call)

## E16: multilingual / short-answer extension (audit WP6)
- Question: does retention loss in E14 survive when options are not letters and the language is not English?
- Data: BLEnD short-answer split in at least three languages (e.g. Spanish, Indonesian, Chinese), 40 items per country, template-capped as in E14.
- Scoring: generation (greedy, 16 new tokens) from the same five models, no letter logits, so deviation D1 does not apply. Answers matched by normalised string against BLEnD's annotated answer sets; the match rule is frozen before scoring. If an LLM judge is used for matching it is named as model-judged, and a 10% sample is checked by a native-speaker annotator (human step needed from the authors).
- Reliability: 3 prompt wordings x 2 sampling seeds at temperature 0.7 in place of option rotations; reliable member = correct in at least 5 of 6.
- Hypotheses to freeze: H1-style Q_rel lower bound > .50 for reliable singletons; descriptive acquired-versus-retained contrast. Cap: 5 models x 3 languages x ~500 items x 6 generations = 45,000 short generations, local only.
- Risks: answer-matching error dominates in low-resource languages; report a matching audit first.

## Retention-aware aggregator (audit WP7)
- Idea: weight each member's answer by P(member reliable on this item), estimated from calibration reliability of the member within the question's template family and country, then take the answer with the largest weight, with family-balanced votes (cap one family's total weight at 1/2).
- Baselines: plurality, competence weighting, Dawid-Skene, the best single model. Equal cost (same members, same calls).
- Fit on calibration only; the 12-presentation reliability from E14 is available for a held-out half of the E14 sample only, so the first test is on the e12 manifest with a leave-template-out split. Success rule to freeze: suppressed-answer recovery above competence weighting with a paired interval excluding 0 and no loss in overall accuracy beyond 1 point.
- Honest prior: on LRB flagship, five aggregator families recovered 38-41% and none beat the best single model, so a gain here is not expected to be large.

## Sandboxed code-execution check (audit item on code suppression)
- Question: is flagship code suppression (100% lost ties) real or an artefact of exact-string comparison of programs?
- Design: take the flagship livecodebench items where at least one member is correct and plurality fails; run all member programs against the benchmark's tests in a throwaway container with no network, CPU and memory limits, 10 s timeout, a fresh read-only filesystem, never on the host. Group programs by pass/fail vectors on the tests and recompute plurality over behaviour classes.
- Constraint: model-generated code must never run outside the sandbox. Needs Docker or a VM; check availability before starting. Until then the paper states that code suppression is not execution-verified (already in the Limitations).
