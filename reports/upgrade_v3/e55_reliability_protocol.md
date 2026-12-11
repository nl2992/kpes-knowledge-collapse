# E55 reliability replication of the BLEnD reliable-singleton result (WP7.1). FROZEN 2026-12-11, before any scoring.

Authorisation: the user said "go with 7.1" (2026-12-11) after being offered my suggested cap of 20,000 model passes. That cap is the hard limit here: **at most 20,000 forward passes in total** (no generation, no API, no downloads). Local GPU only.

## Question
Does the E14/E14-S result replicate on new BLEnD items: when exactly one member of the frozen top-k ensemble reliably answers and the others are reliably wrong, is the plurality wrong on more than half of presentations (almost all of it suppression)? E14 (frozen scoring) gave .622 [.513, .726]; E14-S (natural scoring, the scoring used here) gave .605 [.489, .727], i.e. fragile at n = 26-34 singletons.

## Design (all fixed here)
- **Items:** `experiments/blend/e55_sample.csv` (`experiments/e55_sample.py`): 81 BLEnD MCQ test items per country, 1,296 in total, none in the E14 sample, seed 20261211, 196 templates. **Caveat:** the test split has only 198 templates and E14 used 190, so templates are shared with E14; this is a replication on new items, not on new templates. Bootstrap clusters are templates, as in E14.
- **Models:** only the three frozen top-k members {Qwen2.5-3B-Instruct, Qwen3-1.7B, SmolLM3-3B} at the pinned cached revisions, bf16; no re-selection. (H2/H3 and the greedy ensemble are not replicated here.)
- **Scoring:** the E14-S natural convention: prefix "Answer:" with single letter tokens " A".." D", contextual token check asserted (abort on any mismatch), same prompt wordings f in {0,1,2} and rotations r in {0..3} as E14 (`e14_presentations.render`).
- **Two stages (to fit the cap):**
  - Stage 1: every item, f = 0, r = 0..3, three models: 1,296 x 4 x 3 = 15,552 passes.
  - Screen (frozen): an item is a candidate iff exactly one model is correct in all four stage-1 presentations and each of the other two is correct in at most two of the four. On the E14-S data this screen passes 10.5% of items and captures 29 of the 34 reliable singletons (85%), i.e. it can only lose singletons, never create them.
  - Stage 2: for candidates, the remaining 8 presentations (f = 1,2 x r = 0..3) for the three models: 24 passes per candidate. Budget left after stage 1: 4,448 passes = 185 candidates. If more than 185 candidates, the first 185 in a seeded random order (seed 20261211) are scored and the truncation is reported. Expected: about 136 candidates, about 3,264 passes, total about 18,816.
- **Reliable singleton (as E14, thresholds 10/4):** over the full 12 presentations exactly one of the three members is correct in at least 10 of 12 and the other two in at most 4 of 12; items outside the candidate set are by construction not singletons here.
- **Plurality:** the E14 rule (ties broken by the E12 calibration rank), over the three members.
- **Outcome Q_rel:** mean over singleton items of the share of the 12 presentations in which the plurality is wrong; 97.5% template-cluster Poisson bootstrap (2,000 draws, seed 20261206 as E14), endpoints 1.25 / 98.75.

## Pre-set verdict (H1-rep)
- Feasibility gate: at least 20 reliable singletons; otherwise "not enough singletons" and no verdict.
- **Replicated** iff the gate is met and the 97.5% lower bound of Q_rel is above .50. **Directionally consistent, not replicated under the rule** iff the point estimate is above .50 and the lower bound is not. **Not replicated** iff the point estimate is at or below .50.
- Decomposition reported as in E14 (reliable member itself wrong; correct member outvoted; unavailable part).
- Reported alongside, not used for the verdict: (a) Q_rel on the E14-S singletons restricted to screen-passing items (to show what the screen does to the estimand); (b) a pooled estimate over E14-S and E55 singletons (descriptive); (c) rotation-wise Q_rel.

## Limits stated before running
Same five-model pool context as E14 but only three models are rescored; the bootstrap treats templates as the unit, but shared templates with E14 mean the two samples are not independent; BLEnD contamination is unknown; the screen is a design choice that selects clear singletons (hence report (a)); greedy and the other pool members are out of scope; this is BLEnD MCQ with small models only.
