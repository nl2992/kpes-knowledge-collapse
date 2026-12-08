# KPES overnight sprint: protocol (opened 2026-12-08; user gave all permissions, wants no questions)

Goal: a successful, independently validated retention-aware ensemble (KPES-R) so the paper has a positive ensemble result. Never manufacture results, weaken comparators, cherry-pick populations or change success criteria after seeing outcomes. Report every primary contrast regardless of outcome. Held-out failures are preserved.

## Hard rules
- Branch `experiment/retention-aware-ensemble`; merge to main only when a work package is complete, tested and the paper still builds (numbered body ends p8, no undefined refs). Push every tick that changes something.
- One work item per 10-minute tick. State lives in `reports/overnight_progress.md` (append-only log + checklist). Read it first each tick.
- Local GPU only, no paid API calls. GPU is shared with other projects: check `nvidia-smi` and the process list before launching; run long jobs with nohup, resumable, cached outputs; never poll a job more often than once per tick. Hard cap per GPU stage written in the stage's protocol before it starts.
- Codex 6.1 medium (`codex.exe exec -m gpt-6.1-sol -c model_reasoning_effort="medium" -s read-only -o <file>`) for protocol and result reviews and may be delegated coding. Never retry in a loop when quota-limited. Never high/xhigh.
- Freeze the primary endpoints and inference procedure (commit) before any untouched data is scored. Fit all parameters, thresholds, hyperparameters on development data only. Previously inspected populations (BLEnD test, HELM, LRB, CulturalBench) are development/retrospective evidence, not new confirmation.
- Cluster-aware paired bootstrap, >=2,000 replicates, weights shared across methods and presentations.

## Success criteria (frozen now)
1. >= +2 pp over the calibration-selected best single model (strong: +4).
2. >= +1 pp over the strongest matched-budget ensemble baseline, positive paired CI (strong: +2-3).
3. >= 20% relative reduction in conditional suppression (strong 35%).
4. Lower-quartile group accuracy non-inferior within 1 pp.
5. Success on >= 2 independent benchmark populations (strong 3).
6. Additional inference cost matched or explicitly controlled.

## Work packages
- WP0 freeze + audit (this file, branch, input hashes).
- WP1/E20 cached-output search on HELM MMLU and corrected LLMRouterBench (CPU): ensemble size 2/3/5/8; selection top-k, coverage, pairwise, family-balanced, retention-aware; aggregators existing + R1,R3,R4; group-aware/blind; select (S, theta) on realised dev macro accuracy minus lambda*cost subject to lower-quartile constraint.
- WP2/E21-E22 methods: R1 family-balanced voting; R2 calibrated instance-level probability aggregation; R3 specialist-aware candidate stacker (calibrated prob, top-2 margin, entropy, competence, group competence, supporting count, independent families, agreement, confidence vs strongest member); R4 recovery-vs-destruction override gate with V(x)=P(a1=Y,a0!=Y|x)-P(a0=Y,a1!=Y|x), override when V_hat>tau, tau frozen on dev; R5 disagreement-triggered verification only if compute allows. Start with regularised logistic regression and gradient-boosted trees. Report recovery/destruction per family, group, disagreement pattern. Distinct from "Agreement Before Diversity" (gated replacement): ours is specialist-retention, dependence-aware evidence, preservation of cultural answers.
- WP3/E23 repair BLEnD with the tokenisation-consistent E14-S convention on all 5,081 items x 5 models (25,405 passes; E14-S logits reused), recompute calibration, selection, aggregation, suppression; keep the original failed confirmation. A corrected reanalysis, not fresh confirmation.
- WP4/E24 independent benchmark INCLUDE-2.0 (fallback INCLUDE): 8 languages x 200 items, 5 models, 1 presentation = 8,000 passes; 25% dev / 75% frozen test split by exam/source cluster; 320-item four-rotation subset (4,800 passes). Audit schema, licence, clusters before scoring; run a throughput benchmark first.
- E25 matched-cost, group-blind, model-family holdouts, same-model self-ensemble. E26 final statistics, figures (error decomposition, coverage-retention frontier, recovery vs destruction, accuracy-cost frontier).
- Baselines: best single, plurality, same-model self-ensemble, probability averaging, family-balanced, DFPE-style competence weighting (labelled adaptation), group routing, current stacker, LENS/CAAF/Agreement-Before-Diversity adaptations clearly labelled.
- Deliverables: reports/overnight_protocol.md, overnight_progress.md, retention_method_results.md, claims_audit.md; frozen configs; machine-readable results with hashes; tables; PDF figures; revised manuscript conditional on results (title "Present but Outvoted: Measuring and Recovering Minority Knowledge in LLM Ensembles" only if a method succeeds); unit tests; independent Codex review after freezing the final method; final verdict listing each criterion pass/fail.

## Adaptive rules
Probability averaging wins -> keep as strong baseline and test whether KPES-R adds value. Stacker works but gate does not -> diagnose recovery and destruction separately. Static fails -> instance-level confidence/specialist reliability. Gains vanish at matched cost -> cascade. Final held-out fails -> preserve it, write a new prospective cycle, never tune on test.
