# kpes-knowledge-collapse

ACL 2027 Paper 3 (special theme): *When Stronger Models Know Less Together: Higher-Order Dependence and Knowledge Preservation in LLM Ensembles.*

- [PLAN.md](PLAN.md): the implementation plan, phases, go/no-go criteria and experiment matrix
- [notes/literature.md](notes/literature.md): competitor map and what to extract from each paper
- `papers/manifest.csv`: paper list; `python -I scripts/fetch_papers.py` downloads them to `papers/pdf/` (gitignored)
- `scripts/fetch_data.py`: Hugging Face datasets into `data/raw/` (gitignored)
- `external/`: shallow clones of third-party repos (gitignored, not to be modified):
  `llm_correlated_errors_public` (Kim et al.), `LLMRouterBench`, `BLEnD`

## Setup
```bash
uv sync
uv run pytest
```
