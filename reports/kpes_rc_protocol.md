# KPES-RC confirmation protocol (written 2026-12-09 before any E37 scoring; self-frozen, no external review, user waived ceremony)
Development evidence so far (E23-E36, all inspected, NOT confirmatory): R3p +1.5 pp over plurality on INCLUDE held-out languages, +0.4 on BLEnD; second-stage gates add nothing (AUROC .65); a calibrated probability average captures +1.3 / +0.7 pp, so R3p is NOT clearly better than the simple probability average; certification of the override threshold gives a no-harm guarantee at ~0.1 pp cost (E35).

## Frozen method (KPES-RC)
R3p stacker (ProbStacker, as in src/kpes/retention.py, fixed hyperparameters) fitted on the `fit` part; override threshold on dp = p1 - p0 chosen on the `cal` part by fixed-sequence testing from strict to lenient with a one-sided 95% cluster-robust lower bound on per-item gain > 0 (experiments/e35_certify.py logic); if no threshold is certified the system falls back to plurality. No extra inference. Calibrated temperatures fitted on fit+cal.
Baselines (same members, same single call each): plurality (calibration-rank ties), calibrated probability average (R2), confidence-sum, DFPE-style subject-adaptive exponential weights (stand-in), best single member. CAAF/OW/ISP not evaluated (specs not verified).

## Confirmation data (untouched)
INCLUDE-base-44 (Apache-2.0), 9 languages never used in E24/E29/E30/E31-E36: North Macedonian, Belarusian, French, Georgian, Japanese, Lithuanian, Urdu, Estonian, German; 3,115 items; clusters (language, subject) assigned fit 25% / cal 25% / test 50% (experiments/e37_sample.py, seed 20261214): fit 723, cal 603, test 1,789.
Two regimes (populations), same items: U = unseen families granite-3.3-2b, Falcon3-3B, SmolLM2-1.7B (never used in any fit); S = seen families Qwen2.5-3B, Phi-4-mini, SmolLM3. Scoring: E24 convention, one presentation, local GPU, cap 21,000 passes, token check asserted. Only one benchmark family is available without new downloads, so 'independent populations' = two model regimes on new languages; a second benchmark (MMLU-Pro, GPQA, MuSiQue) would need downloads and the `datasets` package and is NOT part of this run.

## Hypotheses and success rules (from the plan; both regimes must pass for a success claim)
Primary: KPES-RC minus plurality macro-language accuracy >= +2 pp with 95% interval excluding 0, in U and in S.
Strongest-baseline: KPES-RC minus the best of the baselines (chosen on fit+cal, not on test) >= +1 pp, interval excluding 0, in U and S.
Conditional suppression (member right, aggregate wrong, conditional on coverage) reduced >= 15%; lower-quartile language accuracy non-inferior (>= -1 pp vs plurality).
Paired cluster Poisson bootstrap, 2,000 reps, seed 20261211. Declared secondary: calibrated probability average minus plurality (the honest simple-method claim), pooled over the two regimes.
Power note: SE of a paired contrast is about 1.4 pp at 1,789 items, so a true +1 pp effect is not resolvable here; only effects of about +3 pp would be detected reliably. A miss at +1.5 pp must therefore be read as unresolved, not as absence.
If criteria are unmet the paper stays diagnosis-led, with probability-aware aggregation (+1 to +1.5 pp, small, consistent) reported as a modest finding. No retuning after test scoring.
