# E72 protocol (frozen 2026-12-20, before any E72 number was computed)

Scope. A cached-feature version of the roadmap's information-set frontier on the E31 INCLUDE pairs (8,900 items, one challenger pair per item, cached second-stage features, five outer language folds). No new model calls, so cost is counted as features available at no extra inference. The roadmap's I5 (an LLM judge with the question text) needs new inference and is outside this version.

Information sets, nested. I0 the two stacker probabilities (p0, p1). I1 adds the member-support counts (sup0, sup1). I2 adds the member-level probability moments (pm0_*, pm1_*). I3 adds entropy and margin (ent_*, marg_*). I4 adds group accuracies (gacc_*). Oracle is the realised recovery set.

Gate. A logistic regression per set predicts recovery versus destruction on the single-correct pairs, trained on the other four outer folds, applied to the held-out fold; scores pooled out of fold.

Metrics. AUROC on the single-correct pairs and on the pairs the deployed stacker overrides (dp > 0), item bootstrap intervals (1,000 draws). Net gain at the stacker's override rate (override the top-scored pairs), as percent of items, with the bootstrap interval of the difference to the stacker gain. Headroom captured = net gain divided by the oracle gain (recoveries as percent of items).

Success (lenient, fixed now). Some set reaches either 15 percent of the oracle headroom or at least +1 pp net gain over the stacker at the same override rate, with the interval excluding zero. A set that adds less than 0.5 pp over I0 is reported as no incremental information. Full-sample check. The standalone stronger-model control from the roadmap is outside the cached features.
