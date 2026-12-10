# Confirmation protocol — E48 (FROZEN 2026-12-10, committed before any confirmation item is scored)

Supersedes the 2026-12-09 "NOT FROZEN / BLOCKED" note (no method existed then). Method candidate arises from E45-E47 (development).

## Method (frozen; `experiments/e47_frozen_config.json`, built by `experiments/e47_freeze.py` from DEV data only)
Anchor-cascade: anchor Llama-3.1-8B-Instruct (unsloth bnb-4bit; revision per baseline manifest) plus members Qwen2.5-3B, Phi-4-mini, SmolLM3-3B. Per-model temperatures T = [7.0, 2.75, 3.0, 2.0] (fit on all 8,900 dev items by NLL grid). Rule: query the three small members iff the anchor's calibrated max-probability < tau = 0.4440 (the dev median, query rate 0.5 on dev); if queried, answer = argmax of the sum over the four models of log_softmax(logits/T_m); else the anchor's argmax. Prompt/scoring = E24 convention (letter logits after "Answer:", contextual-token check). No parameter is refit on confirmation data.

## Confirmation data (untouched)
All 10,624 INCLUDE-base-44 test items never scored in E24/E29/E30/E37 (list in `experiments/e47_confirmation_item_ids.txt`, SHA-256 ec0903d18da1d032b38adf227355ebfc9faf008a5de1518627fec65904f48956). Two regimes reported separately: (U) 5 never-seen languages (Basque, Hebrew, Kazakh, Nepali, Tamil; 2,600 items), (Q) 8,024 unseen questions in languages seen during development. Cluster = language|subject. Caveat recorded in advance: same benchmark family as development, so this confirms transfer to unseen questions/languages, not to a new benchmark family; a new benchmark family confirmation remains a separate, later step.

## Hypotheses, endpoints, success
Primary (P1): micro accuracy of the cascade minus anchor alone, all 10,624 items, 95% paired cluster-bootstrap CI (2,000 draws, seed 5). Success: lower bound > 0 AND point estimate >= +1.0 pp (the brief's minimum margin over the strongest available cost-matched baseline; anchor alone is the strongest single model at about the same compute as the 3 small members).
Secondary (Holm-adjusted over the 4): S1 cascade minus random cascade at the realised query rate (frozen RNG seed 47); S2 cascade minus 3-small calibrated KPES-R (reported with the brief's +2 pp threshold); S3 cascade minus full 4-member pool (non-inferiority margin -0.5 pp); S4 lower-quartile (by language) accuracy of cascade minus anchor, non-inferiority margin -1.0 pp. Also report U and Q separately, query rate, and cost (params touched per item vs full pool).
Not claimed regardless of outcome: verification of minority answers (E39/E45 show the verifier gain is model strength), cross-benchmark generality, effects at other anchor sizes.

## Power (power_analysis.md addendum)
Dev paired SD of (cascade - anchor) = 0.38, design effect ~1.1-1.25. With N = 10,624 and design effect 1.2: SE ~ 0.40 pp, 80%-power MDE ~ 1.1 pp. The dev effect (+1.39 pp) was found after exploring thresholds on the same data and will likely shrink; at 70% of dev (+0.97 pp) power is below 80%. This is disclosed, not corrected by enlarging the margin.

## Exclusions / failure handling
No item exclusions. Empty/non-finite logits abort the run. If scoring changes batch composition for memory reasons, disclose. A failed primary is reported as failed; the confirmation items are then spent and cannot be reused for a modified method.

## Amendment 1 (2026-12-10, written BEFORE any confirmation outcome was inspected or analysed; scoring in progress)
(1) S2 comparator: the 3-small calibrated KPES-R needs language-group competence tables that do not exist for the five unseen languages, so S2 is replaced by two same-model baselines that need no group table: cascade minus 3-small calibrated probability average (temperatures from the frozen config for the 3 small models) and cascade minus 3-small plurality. KPES-R itself is dropped from the confirmation. (2) Multiplicity: secondaries S1-S4 (S2 counts as one family member, reported for both comparators) use Bonferroni-adjusted 98.75% cluster-bootstrap intervals instead of Holm. (3) S4: Q25 across the 44 languages of per-language accuracy, cascade minus anchor, one-sided non-inferiority (lower bound of the 98.75% interval > -1.0 pp). (4) Random cascade: rng = numpy default_rng(47), item queried iff uniform < realised cascade query rate. Analysis script: experiments/e48_analysis.py, committed before it is run on results.
