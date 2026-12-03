# Cost scope audit (P1), 2026-12-03

Problem found: `experiments/e09_cost_paired.py` averaged each model's API cost over every LRB dataset the model has, not only the 8 datasets retained for the flagship pool, and used fixed absolute budgets.

Fix: cost per question is now the question-weighted mean over exactly the retained datasets (largest split per dataset, as in the loader), asserted complete for all 12 models; budgets are multiples of gpt-5's cost (0.0314 per question, was 0.0406).

Consequence for the paper: ensembles and gaps at the same ensemble are unchanged, but the budget labels move, and the new 1.0x row shows that at gpt-5's own cost the best cheaper ensemble trails it by 5.8 points [-6.9, -4.6] overall and 17.9 [-20.7, -15.2] on the worst dataset (gpt-5 cannot be a member). Manuscript text and README updated. Output: `experiments/e09_cost_paired.json`.

Remaining: costs are per-model means, not re-estimated per split; ensembles capped at 4 members; no deployment weighting beyond retained-question shares.
