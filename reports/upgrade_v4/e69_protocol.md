# E69 protocol (frozen 2026-12-20, before any E69 number was computed)

Question. Does the three-stage diagnosis, computed on calibration data only, choose among interventions better than ordinary calibration-accuracy selection? Cached outputs, no model calls.

Scenarios. Benchmarks HELM MMLU, LRB small, LRB flagship, CulturalBench. For each benchmark, 5 split seeds (grouped_split, 80/20) times 10 random initial pools of 50 percent of the models. Ensemble size k=3 on every benchmark and k=5 on HELM and LRB small. Every action uses exactly k member calls per test question, so the inference budget is matched. The cost of pool expansion is access to extra models, which is reported separately.

Actions (the intervention set). expand: top-k by calibration accuracy over the full pool, plurality. cov: greedy coverage inside the initial pool, plurality. agg: top-k inside the initial pool with subject-competence weighted voting. joint: greedy coverage inside the initial pool with subject-competence weighted voting. Reference points outside the set: base (top-k plurality in the initial pool) and best single model.

Policies (calibration information only). KPES-guided: diagnose the base ensemble on calibration data with the three terms as shares of error (pool absence relative to the initial pool, selection omission, suppression). Rule fixed now. If the pool-absence share is at least 0.50, choose expand. Else if the suppression share is at least 0.50, choose agg. Else if the selection-omission share is at least 0.25, choose cov. Else choose joint. Cal-accuracy: evaluate all four actions on the calibration split and choose the highest calibration accuracy. Fixed policies: always expand, always cov, always agg, always joint. Random. Oracle (best test accuracy, upper bound only).

Metric. Utility is test accuracy. Intervention regret is the oracle utility minus the chosen action utility, averaged over scenarios. Intervals are paired bootstrap over (benchmark, split) clusters, 2,000 draws. Cost proxy is the number of candidate ensembles evaluated on calibration data (KPES 1, cal-accuracy 4).

Success (at least one, as in the roadmap, lenient reading fixed now).
E69-a regret of KPES-guided at least 20 percent below cal-accuracy, interval on the difference excluding zero.
E69-b KPES-guided at least +1 pp test accuracy over the best fixed policy in the pooled scenarios.
E69-c KPES-guided within 0.5 pp of cal-accuracy (non-inferior, paired interval lower bound above -0.5 pp) at a quarter of its calibration cost.

Conditional tree as in the roadmap. A weak or per-regime result is reported per benchmark and per diagnosed regime.

## E69 results addendum and post hoc v2 (written 2026-12-20 after the first run)
First run (seeds 0 to 4, rule v1 above) did not meet E69-a, E69-b or E69-c. See e69_results.md. v1 chose coverage selection whenever selection omission was at least 25 percent of error, which is the intervention the coverage-retention reversal predicts will fail.
Post hoc rule v2, frozen here before the validation run. If the pool-absence share is at least 0.50 choose expand, otherwise choose agg. No coverage action. Validation on fresh scenarios (split seeds 10 to 14, new initial-pool draws, same cached benchmarks), with the same policies, metrics and criteria E69-a to E69-c plus the diagnostic-association analysis below. Because the data source is shared, this is a replication on new draws and not an independent benchmark.
Diagnostic association (both runs pooled). Spearman correlation across scenarios between the pool-absence share and the gain of expand over base, and between the suppression share and the gain of agg over base, and between the selection-omission share and the gain of cov over base.
