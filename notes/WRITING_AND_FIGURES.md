# Writing and figure standard for ACL papers in this project

Every ACL paper in this project follows this standard. It was first applied to the Paper 3 draft
(`paper/main.tex`, "Present but Outvoted"). The workspace-level version is `ACL-27/STYLE.md` (with a
shared `figstyle.py`); this note records how the standard was applied in this repo and the checks
that went with it. Both tools are used as references: we read them and write our own code.

## Tools

- **Prose: academic-humanizer** (https://github.com/AIScientists-Dev/academic-humanizer, `SKILL.md`).
  Clone it outside the repo and read `SKILL.md` before editing.
- **Figures: figures4papers** (https://github.com/ChenLiu-1996/figures4papers, `scientific-figure-making/`).
  Read `SKILL.md`, `references/api.md` (PALETTE, `apply_publication_style`, `finalize_figure`),
  `references/design-theory.md` and `references/common-patterns.md`, and open the PNGs in `assets/`.
  For process, step and component diagrams, the schematics there are the reference
  (`ImmunoStruct_schematic`, `RNAGenScape_schematic`, `VIGIL_teaser`, `Dispersion_motivation`).

## Order of work: study, plan, then build

1. **Study.** Read both tools and look at the reference figures before writing any code or prose.
2. **Plan figures first.** Write `paper/figures/FIGURE_PLAN.md` before plotting. For each figure, record:
   - the reader question;
   - the finding in one sentence, with its number;
   - the chart type;
   - the cached JSON it reads;
   - which table it replaces, if any.
   Replace a table with a figure only when the figure carries the same numbers. Keep the main numeric
   tables, and put any numbers the figure does not print into its caption.
3. **Build.** One script per figure in `paper/figures/`, sharing `style.py`. Every number comes from the
   tracked experiment summaries; nothing is typed by hand. Export PDF and PNG.
4. **Look at every PNG** and revise until it reads at a glance at print size, then check it again in the
   compiled PDF.
5. **Humanize the prose** section by section, then rebuild and check the page limit.

## Figure rules

- Draw at final printed size: column 3.03 in, text width 6.3 in. Minimum font 7 pt.
- Use the figures4papers semantic palette, with fixed colour roles across all figures of a paper (one
  colour per method or error type, documented in the plan). Blue = key quantity, reds = the contrast
  or failure mode, neutral grey = reference or baseline.
- Colour is never the only channel. Use marker shape, hatching, open vs filled markers, and line style.
- Top/right spines off, frameless legends, legends outside the data area, bold panel letters (a, b, c).
- Schematics: one left-to-right flow per row, rounded pastel boxes with a darker outline, block arrows,
  a coloured bold title per component, small concrete examples inside the boxes, and the headline point
  in a tinted callout box.
- Full-width floats go on the page after their definition. Define them where they will land before the
  Discussion, and check the PDF for figures pushed past the references.

## Prose rules (academic-humanizer)

- Never change a number, citation, equation, named method or calibrated hedge ("suggests",
  "consistent with", "descriptive", "exploratory", "conditional on"). Verify with a script that diffs
  numbers, citation keys and hedge counts between the old and new `.tex`.
- Remove em-dashes. Split sentences over about 30 words or with three or more subordinate clauses.
- Cut generic openers, "upshot"/"natural response"-style filler, empty intensifiers and boilerplate emphasis.
- Use verbs no stronger than the evidence: "find"/"measure", not "establish"/"confirm"/"prove".
- Each contribution names its specific result and section.

## Submission checks

- Main content within ACL's 8-page long-paper limit (references and appendix excluded).
- Anonymity: no author names, no repository URL, no acknowledgements; empty PDF author metadata.
- No overfull boxes; inspect every page image for overflow.
