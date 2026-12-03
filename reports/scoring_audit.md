# Scoring audit (P0), 2026-12-03

Script: `experiments/e10_scoring_audit.py`; output `experiments/e10_scoring_audit.json`. Seed 0 split, test questions, k = 5 and 8, selectors top-k accuracy and greedy coverage, all 10 aggregators in `kpes.aggregate.all_aggregators()`, four benches (HELM MMLU, LRB small, LRB flagship, CulturalBench).

| Check | Result |
|---|---|
| Aggregator predicts an answer no selected member gave (including Dawid-Skene, whose MMLU variant could in principle emit an unproposed letter) | 0 questions for every aggregator, selector, k and bench |
| Predicted out-of-candidate answer equal to gold (a correct answer the member-representative scorer cannot credit) | 0 |
| Every selected member unparseable on a question | 0 |
| Identical answer string, different member correctness | 2 of 2,814 multi-member strings on LRB flagship at k=8 (0.07%); 0 elsewhere |
| Effect on top-k plurality accuracy of scoring the winning string by any-correct or all-correct instead of representative | +0.05 points at most (flagship, k=8: .5375 vs .5380); identical elsewhere |

Reading: on these runs the candidate restriction holds, the decomposition is a partition, and the representative-scoring rule does not move any headline. Limits: one seed, two selectors, k in {5, 8}; the candidate restriction is observed, not enforced by an assertion in the library code (a library-level assertion is still to add). Dawid-Skene's domain mismatch is therefore latent, not active, on this data.
