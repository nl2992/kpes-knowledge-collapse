# E49 second confirmation: Global-MMLU-Lite (2026-12-10); protocol confirmation_protocol_e49.md, analysis run once (e49_analysis.json)

Method frozen from E48 (no refit). 4,920 items = 615 questions x 8 languages; cluster = question, 2,000 bootstrap draws. The protocol said this is underpowered for +1 pp (MDE ~4 pp); it is a transfer check. Scoring was uninterrupted; all four score files had 4,920 finite entries, 0 token-check mismatches. Phi-4-mini again leans to option B (40%).

| Method | Acc % |
|---|---|
| Llama-8B anchor | 54.80 |
| 3-small plurality / prob. average | 55.12 / 55.61 |
| random cascade (same query rate) | 55.59 |
| full 4-member pool | 57.05 |
| **cascade** (queried small models on 42.9% of items; cost 0.686 of full pool) | **56.75** |

| Contrast (95% CI, not multiplicity-adjusted) | pp | CI |
|---|---|---|
| **P1 cascade - anchor** | **+1.95** | [+0.47, +3.35] -> label **success** (rule: point >= +1.0, lower > 0); E48 non-replication flag: False |
| cascade - random cascade | +1.16 | [+0.16, +2.17] |
| cascade - 3-small prob. average | +1.14 | [-0.16, +2.44] |
| cascade - 3-small plurality | +1.63 | [+0.26, +2.97] |
| cascade - full pool | -0.30 | [-1.10, +0.47] |
| culturally agnostic subset, cascade - anchor | +2.29 | [+0.48, +4.06] |
| culturally sensitive subset, cascade - anchor | +1.25 | [-1.03, +3.64] |

Per-language cascade-anchor: ar +4.9, en +2.1, es +1.8, fr +1.3, hi +0.8, id +0.7, sw +1.8, zh +2.3 (descriptive; no language lost).

## Reading
- P1 replicates on a different benchmark family: the anchor-plus-small-members cascade beats the anchor alone (+1.95 [+0.47, +3.35]), despite the check being underpowered by design. Combined with E48 (+1.39 [+0.55, +2.28]), the benefit of adding small members to a strong anchor is supported on two datasets, one anchor, one family of small members.
- Gating: here the cascade beats a random cascade by +1.16 [+0.16, +2.17], unlike E48 (+0.37, CI includes 0). Mixed evidence: gating helps modestly on one dataset, not distinguishable on the other; do not claim it as established. The uncorrected 95% CI here is not comparable to E48's 98.75% family-wise CI.
- The cascade is not distinguishable from the full pool on either dataset (-0.30 and +0.08) at ~0.69-0.75 of its cost.
- Cultural-sensitivity split: gain is concentrated in culturally agnostic items; the sensitive-subset CI includes 0 (descriptive only).
- Unchanged limits: single anchor, small members <= 3.8B, MCQ only, cost-matching versus a stronger single model not shown, no verification mechanism.
