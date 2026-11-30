# ARIS round 5 request

Same paper, same lenient ACL theme-track bar (an analysis paper for the knowledge-collapse theme; not a methods paper). Read-only: do not modify files.

Since round 4 (score 8, ready) the draft changed in two ways:

1. **Cultural replication (new Section 8, Figure 6).** CulturalBench-Easy (1,227 four-option questions, 45 countries grouped into 9 regions), answered by a 10-model pool from 5 families: four OpenAI models through the Codex CLI at low reasoning effort (batches of 25 shuffled questions, JSON schema forcing one letter each) and six 1-4B open models scored by option-letter probability. Same selection / aggregation protocol as the other pools (5 seeds, 80/20 split within region, shared-question bootstrap). Also run with the 45 countries as groups.
   - Code: `experiments/e07_culturalbench_codex.py`, `experiments/e07_culturalbench_local.py`, `scripts/build_culturalbench_bench.py`, region/continent pooling in `src/kpes/aggregate.py` (`CULTURAL_DISCIPLINE`), MC format in `src/kpes/decompose.py`.
   - Summaries: `experiments/e02_summary_culturalbench*.json`, `e04_summary_culturalbench*.json`, `e08_summary_culturalbench*.json`.
2. **Presentation pass.** Six planned figures (`paper/figures/`, plan in `FIGURE_PLAN.md`) replace the E1 table, the decomposition table and the old decomposition figure; the pre-named aggregation table moved to appendix Table `tab:named` (its worst-group CIs are quoted in Section 7); prose edited for clarity with numbers and citations unchanged.

Please check, in `paper/main.tex` and `paper/main.pdf`:
- every number in Section 8, the abstract and the new contribution item against the culturalbench summaries;
- whether the cultural claims are scoped correctly (pool size and lopsidedness, region grouping, country-level CIs);
- whether the figures read correctly and match their captions;
- the 8-page limit (main text should end on page 7) and anonymity.

Return: `Score: X/10`, `Verdict: ready | almost | not ready`, then remaining weaknesses ranked by severity, each with a minimum fix.
