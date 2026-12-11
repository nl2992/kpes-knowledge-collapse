# E50 ablations (EXPLORATORY; no new model runs)

Source: cached E48 (10,624 items, 395 clusters) and E49 (4,920 items, 615 clusters) scores, frozen temperatures and tau, `experiments/e50_ablations.py` -> `e50_ablations.json`. Run after the confirmations; nothing is tuned or selected on these data. These are descriptive and **do not replace** the frozen E48/E49 primaries. 95% cluster-bootstrap CIs, no multiplicity correction. Accuracy points shown (E48 / E49), anchor 48.36 / 54.80, full pool 49.67 / 57.05.

## 1. Gating signal x query rate (cascade accuracy; advantage over a random cascade at the same rate, pp)
| Rate | max-prob (frozen) | margin | entropy | random (20 seeds) |
|---|---|---|---|---|
| 25% | 48.86 / 56.04 (+0.14 / +0.80 vs random) | 49.52 / 56.26 (+0.80 / +1.03) | 48.75 / 56.06 | 48.72 / 55.23 |
| 54% (E48 rate) | 49.80 / 56.81 (+0.77 / +0.92) | 49.92 / 56.89 | 49.27 / 56.67 | 49.03 / 55.89 |
| 75% | 49.81 / 57.07 | 49.84 / 57.03 | 49.78 / 57.01 | 49.33 / 56.41 |
- Confidence gating beats random querying at matched rate for every signal on both datasets at 25-54% (E48 entropy at 43% is the one exception, ~0). The E48 frozen-tau "no gating effect" (+0.37 vs one random seed, CI crossing 0) was a single-seed comparison; the 20-seed average gap is +0.77 at the same rate. I still treat gating as modest and unproved: it is a descriptive reanalysis, and intervals are in `e50_ablations.json`.
- Margin is slightly better than max-prob in both datasets (+0.1 to +0.7 pp), but this was not prespecified and the differences are within noise; no change to the frozen method.
- Headroom: an oracle that queries exactly when the anchor is wrong reaches 59.0 / 65.1, so gating is far from its ceiling; the ensemble gain is limited by the gate's weak ability to find anchor errors.
- Anchor-confidence quintiles show where gain lives: lowest-confidence quintile gains +2.2 / +6.2 pp from the full pool, highest quintile -0.85 / 0.0 pp (E48 mildly harmful at high confidence).

## 2. Which small members matter (frozen tau, log-prob sum)
- E48: Qwen2.5-3B alone +1.21 pp over the anchor; all three +1.39; Phi-4-mini alone +0.40; SmolLM3 alone +0.34.
- E49: SmolLM3 alone +1.95; Qwen alone +1.79; Qwen+SmolLM3 +2.60 (best); Phi-4-mini alone -0.06; all three +1.95.
- The useful member differs by dataset; Phi-4-mini adds little in either. Pairs including Qwen cost ~11B parameters per item versus ~13B for all three at about the same accuracy. This is post-hoc: do not pick a subset on this evidence for the paper's headline method.

## 3. Combiner at the frozen gate
Log-prob sum 49.76 / 56.75; 4-way probability average 49.64 / 56.87; anchor weight 2 49.92 / 56.97. Differences < 0.25 pp: the combiner is not the lever.

## Take-aways for the paper
1. The robust claim stays: adding small members to a strong anchor helps (two datasets, primaries met).
2. Gating deserves an honest "directionally helpful, modest, signal-agnostic" statement; evidence against random is mixed across the frozen tests and positive in the 20-seed reanalysis.
3. The large untapped gap to the oracle gate (about 10 pp) is where a real method could still contribute, but a learned gate was not tested.
