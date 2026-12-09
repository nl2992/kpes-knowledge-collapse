# KPES 2.0 loop (started 2026-12-09): risk-controlled recovery of minority predictions (KPES-RC)
Source: user's pasted plan. Rules: local GPU only, no paid API; E23-E31 data are DEVELOPMENT (inspected); confirmation only on new untouched data with method, baselines and hypotheses frozen first; no tuning on confirmation; Codex 6.1 medium for helper work only (no retries); commit+push each item; numbered paper body ends page 8; report failures honestly (a failed criterion is reported, not retried on the same test data).
Success criteria (frozen now, from the plan): minimum = +2 pp over plurality (CI excludes 0), +1 pp over strongest matched-budget baseline, >=15% conditional suppression reduction, worst-quartile non-inferior, >=2 independent populations, 0% extra inference for the primary method. If unmet the paper stays diagnosis-led.

## Checklist (one item per tick)
- [ ] 1. E32/E33 cached development: recovery/destruction estimators (3-class and separate p_R, p_D), dependence-aware features (pairwise error correlation, family, disagreement pattern, per-language reliability, historical reliability by disagreement pattern), RC-1..RC-5 with nested language-fold CV, Pareto curves; add BLEnD E23 as extra population
- [ ] 2. E34/E35 risk control: asymmetric gate lambda,tau, certify with a calibration split (learn-then-test style bound on harm), fallback to plurality; decision-theoretic identity and optimal-rule statements written for the paper
- [ ] 3. E36 baselines on cached logits: probability averaging, confidence weighting, Dawid-Skene, DFPE-style, CAAF-style, higher-order/LENS-style where inputs permit; faithful specs fetched first, else labelled stand-ins
- [ ] 4. Select and freeze one architecture on development; write reports/kpes_rc_protocol.md with hypotheses, baselines, data, success criteria
- [ ] 5. Feasibility for new regimes: which stronger/unseen-family models fit 8 GB (4-bit?), cached/licensed checkpoints; candidate external benchmarks (MMLU-Pro, GPQA, MuSiQue): overlap, licence, availability
- [ ] 6. Score new models/benchmarks under hard caps (E37), then confirmation run on untouched data with frozen method
- [ ] 7. E38 adaptive verification at matched cost (only if 1-6 positive and budget allows)
- [ ] 8. Rewrite paper around KPES-RC if criteria met, else keep diagnosis-led; claims audit; tests; push

## Log
- 2026-12-09 tick0: E31 on cached development data: second-stage gate AUROC .65, no gain over R3p (reports/e31_results.md). Pivot to full plan approved by user.
