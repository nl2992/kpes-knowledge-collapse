# Current review (2026-12-16) - internal, same agent that did the work; not external validation

Manuscript: "Present but Not Aggregated" (restructured; on local branch submission-2026-12). 19 pages, Discussion starts p.8, builds cleanly from a fresh copy. Everything below this section is history and describes older manuscripts.

## What the paper now supports
- A three-way account of plurality error (pool absence, selection omission, suppression) on four pools, all k, with intervals. Which term is largest depends on pool and k.
- Coverage selection raises MMLU worst-subject oracle coverage (9.2-17.4 points, greedy coverage, k>=3) and lowers voted accuracy. It does not replicate on LLMRouterBench or CulturalBench.
- On top-k LRB ensembles, the best aggregators recover 38% (small) / 36% (flagship) of suppressed answers gross; net suppression reduction is at most 12% / 23%.
- A cascade beats its own anchor on two unseen sets; not two stronger anchors.

## Weaknesses a reviewer can press
1. No positive method. The one frozen retention method failed its held-out test.
2. The "reliable member is outvoted" result does not survive held-out measurement (no lower bound above .50).
3. Net recovery by aggregation is small once destroyed correct answers are counted.
4. Up to about half of small-pool code suppression could be exact-string voting (bound only; no execution).
5. Baselines are adaptations: DFPE is reimplemented only on the LRB pools (E66, post hoc; clustering merged nothing) and elsewhere only its weighting step is used; MI and plurality-greedy selectors are not reproductions.
6. Cascade: the gate is not shown to matter; prior art covers the mechanism.
7. Multiple choice carries most cultural and multilingual evidence; no human annotation.
8. Option-order sensitivity is open: neither E59 nor E61 met the pre-set +/-5 pp bound (D +3.3 and -1.1, opposite signs).
9. Numbers in the appendix tables are script-generated and were not re-derived in this pass.

## Verdict (internal)
A diagnosis paper with honest negative results. The restructure and corrections make its claims match its files better; they add no new evidence for acceptance. Not re-scored: a self-assigned score would not be informative.

---

# Adversarial review of the current state — INTERIM (internal, written by the same agent that ran the work; not external validation; no score inflation)

Evidence base as of 2026-12-09: manuscript at b2478b5 (diagnosis-led); upgrade-v3 development results E38-E44.

## What the upgrade programme has actually established
- Diagnosis reproduced exactly: headroom 1,807/8,900 (+20.3 pp); deployed R3p 691 recovered vs 558 destroyed, net +1.49 pp.
- Headroom captured is 7.4% (target >= 15%). Decision-relevant AUROC is .555 on overridden pairs, .649 only on the easier all-single-correct population.
- Features beyond the stacker score (competence, confidence, support) add nothing (E40). Small verifiers (Falcon3-3B, granite-2b, Qwen-1.5B; V1/V2/V3/V5) add nothing (E39, incremental AUROC <= +0.006, CIs include 0). Composition selection has no headroom on the 5-model pool (E43).
- Same-cost comparison: KPES-R beats plurality by +1.49 pp but beats calibrated probability averaging by only +0.25 pp [-0.20, +0.70] (E44).
- **No positive method (contribution 3) exists.** KPES-V as specified has not produced a working component; the stronger-verifier test is unrun (needs bitsandbytes install or API budget approval).

## Reviewer 1 — ensemble / inference-time compute
Strongest contribution: availability-vs-suppression accounting with exact attribution. Strongest objection: no method beats a calibrated probability average at equal cost. Rejection grounds: no new method; 3-model, <=3B pool; baselines are stand-ins. Missing controls: stronger-model-at-equal-cost, self-consistency, LLM judge, published-method reproductions. Supports main-track acceptance? Not as a methods paper; borderline as a diagnostic/analysis paper if baselines are tightened. Minimum work: stronger-verifier test, full-pool baselines, reproduced competitor.
## Reviewer 2 — statistics / experimental design
Strongest contribution: preregistered confirmation that was allowed to fail (E37) and honest reporting. Objection: every dataset used here is inspected; E37 power (~2.7 pp MDE) cannot resolve effects the paper cares about; +1 pp over a cost-matched baseline needs ~13k items (power_analysis.md). AUROC reported on an easy population in the abstract-era text; must be restated on the overridden population. Missing: a frozen confirmation protocol and an untouched benchmark family. Minimum work: fix the endpoint population, freeze N, acquire untouched data.
## Reviewer 3 — multilingual knowledge / homogenisation
Strongest contribution: language-resolved suppression evidence (30 INCLUDE languages; 9 net-negative under the deployed rule). Objection: multiple-choice letter logits are not free-form knowledge; no free-form arm yet (WP7.2); reliability of retained minority answers not re-established under the corrected scoring (WP7.1). Minimum work: the free-form BLEnD arm with audited semantic matching and the reliability replication.

## Verdict (internal)
The paper is currently a solid diagnosis/analysis paper with an honest negative result about recoverability; it is not an 8.5/10 methods paper, and nothing in v3 so far changes that. The only route to a positive method still open is a stronger evidence source (stronger verifier, evidence-grounded V6, or new model families), each of which needs user approval for compute/downloads/budget. Do not restructure the manuscript around a recovery claim.

## Addendum (2026-12-10, after E39 Llama and E45)
Update to the evidence: an 8B local verifier passed the E39 decision rule, but E45 shows the gain is the stronger model's own knowledge: Llama-8B alone (49.55%) beats the 3-member KPES-R (47.72%) by +1.83 pp [+0.35, +3.31] at about equal compute, and in a 4-member ensemble KPES-R adds +0.15 pp [-0.55, +0.84] over a calibrated probability average. Reviewer 1's objection is now confirmed rather than hypothetical (an equal-cost stronger single model beats the method), and it is the more serious rejection ground for any methods framing. Still no positive KPES-V; recommendation unchanged: keep the paper diagnosis-led, and report the E39/E45 results as a transparent negative on verification-based recovery. A reframe worth considering (not tested): the paper's "present but outvoted" decomposition applied to ensembles around a strong member (4-member vs Llama alone: +1.4 pp [+0.3, +2.5] at about 2x compute). All development data; nothing confirmed.

## Addendum (2026-12-11, after E48/E49 confirmations, E50/E51 controls, manuscript update) — internal, same agent
- Positive but narrow: the anchor cascade beats its anchor on two never-scored sets (+1.39 [+0.55, +2.28]; +1.95 [+0.47, +3.35], the second underpowered by design). Not shown: that the confidence gate matters (random-querying contrast +0.37 [-0.40, +1.12] and +1.16 uncorrected), any order effect (E51), lowest-quartile-language non-inferiority (S4 failed), or superiority to a cost-matched stronger single model (none available). No verification result.
- Reviewer 1 would say: the cascade is established prior art; the gain is the added members; the gate is weak (oracle 59.0/65.1 vs ~50/57); one anchor, tiny pool. Our best response is the diagnosis plus honest scoping, which the manuscript now does.
- Reviewer 2 would say: E49 has 615 effective clusters; ablations are post-hoc on confirmation data; E48 secondary CIs are family-wise while E49's are not. All disclosed; none fixable without new data.
- Reviewer 3 would say: MCQ letter logits only; free-form arm (WP7.2) and reliability replication (WP7.1) are missing; Phi-4-mini's option-B bias (40-46%) was noted but not controlled.
- Verdict (internal): still a diagnosis-led paper with one modest, honestly bounded positive result; I would not claim 8.5/10. Largest remaining upgrades need new generation: free-form multilingual arm, a learned gate (headroom to the oracle is ~10 pp), a second anchor, and a full-text novelty read.
