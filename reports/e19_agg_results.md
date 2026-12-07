# Retention-aware aggregator: results (frozen protocol, 2026-12-05)

Reliability-weighted voting (logistic regression on calibration labels from 600 items x 12 presentations x 5 models) versus competence weighting, on the 3,489-item BLEnD test split with cached P0 logits.

| ensemble | suppressed items | recovery: reliability minus competence (97.5%) | accuracy: reliability minus plurality (97.5%) | primary supported |
|---|---|---|---|---|
| topk (primary) | 555 | -2.7 pp [-6.7, +1.1] | -0.3 pp [-1.3, +0.6] | False |
| greedy (secondary) | 609 | -1.3 pp [-5.2, +2.3] | +1.0 pp [-0.1, +2.0] | False |

**Verdict: not supported.** For the primary top-k ensemble the point estimate is negative and the interval includes zero, so reliability weighting does not recover more suppressed items than competence weighting. The safety gate (lower bound above -1 point) also fails narrowly for top-k. The greedy ensemble shows the same null. This matches the prior stated in the protocol.

Codex 6.1 medium review (`review-stage/E19_AGG_REVIEW.md`): no defect in label/feature alignment, member order, bootstrap rows, macro-country handling or label threshold. Two notes: calibration accuracy tables used in the tuning folds include the held-out fold (affects only the choice of C), and the secondary family-capped variant was not run. Neither changes the primary null.

Scope: scored with the E14 convention and deviation D1; evaluation uses single-presentation cached logits; the labels measure repeatable answer production, not knowledge. Report as a negative result; no paper claim depends on it.