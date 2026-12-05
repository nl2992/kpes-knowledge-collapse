# Kim et al. correlated-errors diagnostic on our pools (E17)
`experiments/e17_kim_diagnostic.py`, output `experiments/e17_kim_diagnostic.json`. For each model pair with at least 30 questions where both are wrong and both gave a parseable answer: P(identical answer | both wrong). Pooled over pairs weighted by joint-wrong count; 95% question-level bootstrap (200 reps, seed 17). Cached outputs.

| Pool | Models / pairs | Pooled agreement | 95% CI | Reference |
|---|---|---|---|---|
| HELM MMLU | 79 / 3,081 | .619 | [.613, .625] | chance .333 (uniform over 3 wrong options) |
| LRB small | 20 / 190 | .318 | [.311, .327] | free strings, no chance reference |
| LRB flagship (no SimpleQA) | 12 / 66 | .251 | [.241, .261] | free strings, no chance reference |

Reading: on four-option MMLU, two wrong models give the same wrong answer 62% of the time, against 33% by chance, matching Kim et al.'s "about 60%". The LRB numbers are not comparable: answers are free strings or code, where identical wrong outputs are rare, so low agreement does not mean independent errors. The diagnostic says the same-wrong-answer mechanism behind suppression is present on MMLU; it does not by itself measure suppression.
