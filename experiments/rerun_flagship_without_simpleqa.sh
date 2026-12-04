#!/bin/bash
# Re-run every analysis that touches the LRB flagship pool after excluding simpleqa (grader-letter "predictions").
set -ex
cd "$(dirname "$0")/.."
rm -f data/processed/llmrouterbench_flagship_bench.npz  # force rebuild so exclusions apply
cd "$(dirname "$0")/.."
export PYTHONPATH=src
python experiments/e02_e04_selection.py --bench llmrouterbench_flagship
python experiments/e08_aggregation.py --bench llmrouterbench_flagship
python experiments/e08_aggregation.py --bench llmrouterbench_flagship --groups aime gpqa livecodebench livemathbench --tag shared4
python experiments/e09_cost_paired.py
python experiments/e09_capability.py
python experiments/e09_capability_ci.py
python experiments/e10_scoring_audit.py
python experiments/e09_audit_normalisation.py
python experiments/e11_code_ast_audit.py
python experiments/e03_e06_e09_e10.py
python experiments/e09_fixed_coverage.py
python experiments/e13_coverage_retention_attribution.py
python experiments/make_paper_tables.py
echo ALLDONE
