# E70A results (run 2026-12-20; protocol e70a_protocol.md frozen before running)

Code experiments/e70a_semantic_reaggregation.py, output experiments/e70a_semantic_reaggregation.json. 200 BLEnD items, five open-weight models, adjudicated E65 labels (unsure counts as wrong), all5 ensemble, representative rule.

| vote classes | classes per item | plurality % | suppressed items | suppression share of error % |
|---|---|---|---|---|
| V0 exact string (E54 rule) | 4.3 | 37.0 | 41 | 32.5 |
| V1 normalised string | 4.2 | 38.5 | 38 | 30.9 |
| V2 automatic cluster, no gold | 3.7 | 38.0 | 39 | 31.5 |
| V3 human groups (both annotators agree) | 4.3 | 37.0 | 41 | 32.5 |
| V4 oracle correct class (uses gold) | 3.9 | 44.0 | 27 | 24.1 |

Coverage is 57.5 percent in every row, so the V0 to V4 gap is 7.0 points of plurality accuracy. The automatic cluster recovers 14 percent of that gap (1 point) with no gold. Under the any-member sensitivity rule V2 reaches 42.0 percent, which credits a class when any member is right and therefore uses gold at scoring time. The human groups add no merges beyond V0 because the two annotators rarely gave the same group number to the same answers.

## Criteria
E70A-a (V2 recovers at least 25 percent of the gap without gold): not met (14 percent).
E70A-b (suppression remains at least 10 percent of error after semantic aggregation): met. Even with the oracle correct class the suppression term is 24.1 percent of error (27 items), and 31.5 percent under the deployable cluster.

Tree branch. String matching explains a minority of the free-form suppression term. The majority remains after meaning-level grouping, so the claim for free-form tasks is that meaning-level aggregation reduces the term modestly and leaves most of it.

Correction (ARIS round 3). The analysed sample is 200 items (280 is the number of annotation disagreements). V2 is a lexical cluster, and V3 adds no merges because the annotators did not group paraphrases, so neither validates semantic clustering.
