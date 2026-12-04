# Figure plan (Paper 3: "Present but Outvoted")

Written before any plotting code. Style follows figures4papers (`scientific-figure-making`):
semantic palette (blue = key quantity / proposed, reds = suppression / contrast, neutral = reference),
top/right spines off, frameless legends, PDF + PNG export at 300 dpi. Every figure is drawn at its
final printed size (column = 3.03 in, text width = 6.3 in), so 7 pt in the script is 7 pt on the page.

Shared code: `style.py` (PALETTE, `apply_publication_style`, `finalize_figure`, data loaders).
All numbers are read from the tracked JSON summaries in `experiments/`; nothing is typed by hand.

Lessons taken from the figures4papers schematics (ImmunoStruct, RNAGenScape, VIGIL, Dispersion):
- Fig 1 was redrawn on 2026-12-04 after viewing the VIGIL teaser, Dispersion motivation, ImmunoStruct and RNAGenScape images: one worked example (a BLEnD-style question, five model glyphs, vote tally, verdict card), gradient block arrows, bold monospace key words, speech-bubble card, a tinted headline pill; the pipeline panel moved to the caption.
- one left-to-right flow per row, rounded pastel boxes with a darker outline, block arrows between stages;
- a coloured bold title over each component instead of a legend;
- panel letters (a, b) in bold at the top-left;
- the "point" of the figure set off in a tinted callout box (Dispersion's red question box);
- small concrete examples (sequence chips, molecules) inside the boxes rather than abstract labels.

| Fig | Reader question | Finding (one sentence, with its number) | Chart type | Data | Replaces |
|---|---|---|---|---|---|
| 1 (teaser, `fig1_schematic`) | What is being measured? | Ensemble error splits into unavailable (no member right) and suppressed (a member right, aggregate wrong); suppression is 54--63% of plurality error at k=8. | Schematic: pool → selector → per-question answers → aggregator → answer (row a); error taxonomy with answer-chip examples (row b). Matplotlib patches. | `e08_summary*.json` (only the 54--63% range in the callout) | -- |
| 2 (`fig2_jointfail`) | Is joint failure explained by pairwise statistics, by one latent factor, or by neither? | Empirical all-wrong rates sit between the two models: R_emp/R_pair = 0.818 and R_emp/R_IRT = 1.191 at k=8. | Point + 95% CI whisker vs k, reference line at 1, shaded "over-predicts / under-predicts" halves. Column width. | `e01b_r1_summary.json` → `global` | Table 1 (E1) |
| 4 (`fig4_tradeoff`) | Does adding coverage buy voted accuracy? | On HELM, coverage selectors raise worst-subject coverage (.630 → .804/.822) but every aggregator leaves them at or below top-k voted accuracy; on LRB, aggregation lifts accuracy above best single overall but not on the worst group. | Scatter at k=8: x = oracle coverage, y = voted accuracy; marker = selector, open = plurality, filled = subject competence, bar = range over all 10 aggregators; dashed = best single, dotted = pool routing. 2 rows (overall, worst group) × 3 pools. Text width. | `e08_summary*.json` (acc, overall cov), `e02_summary*.json` + `e04_summary*.json` (worst-group cov; checked identical to e08 for overall cov) | -- |
| 3 (`fig3_composition`) | Where does ensemble error come from, and how is the correct answer lost? | Suppression grows with k and is the majority at k=8 in all pools (63/58/54%); on multiple choice it is mostly outvoting, at k=2 it is all lost ties. | Stacked bars per pool × k, top-k vs greedy coverage side by side: unavailable / outvoted / fragmented / tie lost (absolute error %), suppression share printed above top-k bars. Text width. | `e08_summary*.json` → `table[k][sel].plurality.dec_*`, `suppression_types[k][sel].overall` | old `fig_decomp` + Table (decomp shares) |
| 5 (`fig5_ncal`) | Does minimax selection catch up with more calibration data? | Pairwise diversity stays ahead of KPES-2 at every n_cal; at k=8 the gap is 4.7--7.1 points with CIs excluding 0 from 50 to 250 questions. | (a) worst-subject coverage vs n_cal at k=8 for pairwise-div, KPES-2, KPES-3, blend, greedy cov, top-k; (b) KPES-2 − pairwise-div gap vs n_cal for k=3,5,8 with shared-question bootstrap CI band and zero line. Column width. | `e05_summary.json` (natural), `shared_ci_e02_e05.json` → `E5.natural` | (main-text pointer; appendix Table E5 kept as the numeric record) |
| 6 (`fig6_cultural`) | Does the split hold for cultural knowledge? | On CulturalBench (9 regions, 10 models), suppression is 56/77/82% of plurality error at k=3/5/8, coverage selection moves worst-region coverage by at most 1.6 points, and aggregation reaches but does not pass the best single model. | (a) worst-region coverage vs k per selector; (b) error composition T vs C; (c, d) voted accuracy at k=8, overall and worst region, plurality vs subject competence vs aggregator range. Text width. | `e02/e04/e08_summary_culturalbench.json` | -- |

Tables kept: selection table (worst-subject coverage by selector × k; main numeric record of E2/E4),
pre-named aggregation contrasts (Table agg, CIs), and the appendix tables (E5, suppression by format,
all named contrasts). Level CIs are not stored per selector for E5, so Fig 5a shows means only and the
uncertainty is carried by the paired-difference band in 5b.

Colour roles (consistent across figures):
- selectors: top-k = neutral grey `#767676`, greedy coverage = `teal`, pairwise-diverse = `blue_main`, KPES-2 = `red_strong`, KPES-3 = `violet`, blend = `red_2`;
- error parts: unavailable = `blue_secondary`; outvoted / fragmented / tie lost = `red_strong` / `red_2` / `red_1`, plus hatching for grayscale.
Colour is never the only channel: markers differ by shape and stacked segments by hatch.

## Final numbering and build

LaTeX numbers figures in placement order. Full-width figures are defined one section before the text that
uses them so they land before the Discussion, which fixes the printed order as: 1 schematic, 2 joint failure,
3 error composition, 4 coverage vs accuracy, 5 scarce calibration, 6 cultural knowledge. File names carry the
printed number. The former Table 2 (pre-named contrasts) moved to the appendix table of all named contrasts;
its worst-group vs best-single CIs are quoted in the text.

Rebuild every figure (from `paper/figures/`):

    for f in fig*.py; do python $f; done

## Review log (rendered PNGs checked at print size)

- Fig 1: subscript glyphs missing in Arial (switched to mathtext), equation and callout overflowed their boxes (shortened), all text raised to 7 pt.
- Fig 2: legend covered the k=3 points (moved above the axes).
- Fig 3: y-label too long for the panel (shortened to "gap (points)", title carries the contrast).
- Fig 4: T/C labels collided with k labels and percentages crowded the neighbouring bar (T/C in axis coordinates, share centred over each pair).
- Fig 5: row label collided with the pool title (moved the row meaning into the axis labels).
- All figures: minimum font 7 pt; colour never the only channel (marker shape, hatching, open/filled).
