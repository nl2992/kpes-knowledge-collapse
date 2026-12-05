# E14-S: tokenization-consistent rescoring (2026-12-05; protocol `reports/e14_natural_protocol.md`)
Same 640 items, 12 presentations, five models, frozen k=3 ensembles; prefix "Answer:" with single tokens " A".." D". Contextual token check: 0 mismatches in 30,720 checks for every model (the frozen scoring failed all of them). Logit hashes: `experiments/blend/e14_natural_logit_hashes.txt` (written before the analysis). Outputs: `experiments/e14_analysis_natural.json`, `experiments/e14_natural_compare.json`. The Codex review of this protocol requested no change to the design; the meta files carry the label "D1" from the pre-validation code and should be read as variant natural.

## Verdicts under the frozen rules (97.5% template-cluster intervals)
| | E14 (frozen scoring) | E14-S (natural scoring) | Verdict under natural scoring |
|---|---|---|---|
| H1 top-k: reliable singletons | 26 (23 templates) | 34 (25 templates) | gate (>= 20) met |
| H1 top-k: Q_rel | .622 [.513, .726] | .605 [.489, .727] | **not supported: lower bound .489 is not above .50** (partial band) |
| H1 greedy (secondary) Q_rel | .617 [.511, .710] | .647 [.534, .763] | would pass |
| H2 diff acquired - retained | -.673 [-.787, -.525] (26 / 496 items) | -.616 [-.818, -.384] (16 / 505) | supported, descriptive |
| H3 D | +.010 [-.010, +.029] (1,202 pairs) | +.009 [-.009, +.026] (1,212 pairs; 847 wrong-consensus, 365 ties) | not supported |

H1 flips for the preregistered top-k ensemble under the frozen reporting rule: the estimate barely moves (.622 to .605) and the interval widens slightly, but the lower bound falls from .513 to .489. Decomposition under natural scoring (95% intervals, unlike the 97.5% decision intervals): reliable member wrong .056, correct member outvoted .549 [.445, .659] (frozen: .074 and .548). The H1 result is therefore not robust to the scoring convention, in the strict sense the rule defines; the descriptive picture (plurality wrong on about 60% of such presentations, almost all of it suppression) is stable.

## How much the convention matters
13.5% of all member predictions change. Per-model change rates: Qwen2.5-1.5B 17.5%, Phi-4-mini 17.6%, Qwen2.5-3B 12.4%, SmolLM3 11.0%, Qwen3-1.7B 9.3%. Accuracy increases for all five models, by 0.065 to 2.786 percentage points. Reliable-singleton membership overlaps only partly: top-k 18 of 26 frozen singletons stay (16 gained, 8 lost); greedy 16 of 27 (14 gained, 11 lost).

## Claims
- H1 as preregistered is not supported under the natural convention (lower bound .489); report it as fragile in both directions. The paper's H1 statement now carries both numbers.
- H2 and H3 conclusions are unchanged.
- Limits: the E12 calibration, the frozen ensembles and the BLEnD primary results still use the old convention; E14-S does not re-select ensembles.
