# Statistics and split audit for the v4 analyses (C3, 2026-12-20)

Splits (e86_split_audit.json). The E86 audit covers the 80/20 grouped splits used by E69, E74, the 80/20 benchmark runs listed in e86_split_audit.json; later experiments reuse that split function without a separate audit; E68 and E84 also use 50/50 partitions, which the audit does not certify. Every audited benchmark and seed splits questions 80/20 within each group (subject or dataset), so calibration and test are disjoint in questions in all 60 checked benchmark and seed combinations and share groups by design (the paper states this in Setup). Generalisation to unseen groups is tested only by the leave-one-benchmark-out and leave-one-family-out analyses (E68, E74-9, E77, E78, E84). The two LRB pools share 1,434 questions, so any analysis that trains on one pool and tests on the other is not question-disjoint, and E78 drops the other LRB pool from training for the LRB holdouts.

Units and intervals.
- Main-paper accuracy tables: micro over test questions, means over five split seeds. BLEnD and CulturalBench region results are macro where stated.
- E68, E77, E84: ensembles are the units, so intervals understate dependence among ensembles that share models and questions. Per-split signs are reported.
- E69, E69b, E74: scenario clusters (benchmark, k, seed); E79 re-estimates the tournament by resampling questions and, separately, groups, within each benchmark. Policies stay fixed, so these intervals condition on the fitted policies, pool draws and calibration splits. The two LRB benchmarks are resampled independently although they share questions.
- E31, E72, E76, E81: items or language clusters; E76 and E81 give item and language-cluster intervals.
- E75, E75b: medians of absolute discrepancy against a finite held-out reference, not confidence bounds.
- E80, E83: five split seeds as clusters, ensembles fixed.

Scope. These analyses reuse the same cached benchmarks, so they are post hoc, and no interval here is a replacement for fresh-data confirmation (C13).
