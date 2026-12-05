# E18: coverage at matched capability (descriptive, cached outputs, 2026-12-04)
`experiments/e18_matched_capability.py` -> `experiments/e18_matched_capability.json`. 4,000 random 3-model subsets per pool; OLS of conditional suppression ((C-A)/C) and of plurality accuracy A on oracle coverage C, controlling strongest-member accuracy and mean member accuracy; plus item-level gains and losses of plurality against the strongest member.

| Pool | Coef of C on cond. suppression | Coef of C on accuracy | Plurality minus strongest | Items gained / lost vs strongest |
|---|---|---|---|---|
| HELM MMLU | -0.21 | +1.06 | -1.5 pts | 2.7% / 4.2% |
| LRB small | +0.87 | +0.17 | +1.1 pts | 3.2% / 2.2% |
| LRB flagship | +0.71 | +0.43 | +0.5 pts | 2.0% / 1.6% |

Reading and caveats: coverage and strongest-member accuracy are almost collinear across random subsets (r = .93, .95, .97), so the coefficients are unstable and no intervals are given (subsets overlap). With that caveat, at fixed capability higher coverage does not raise conditional suppression on HELM (negative coefficient) and does on both LRB pools (+.7 to +.9). Plurality beats the strongest member of a random 3-subset only on the LRB pools; on HELM it loses 1.5 points, gaining 2.7% of items and losing 4.2%. This is consistent with the paper's pool-dependent story but is not an additional claim: it is not in the paper and should not be quoted without a controlled design (for example capability-stratified subset sampling with bootstrap over questions).
