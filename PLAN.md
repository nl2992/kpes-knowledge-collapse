# Paper 3 — Implementation Plan

> **Status note (2026-12-03):** this is the original plan. The paper was reframed as the analysis paper *Present but Outvoted* (see [README.md](README.md) and `paper/main.tex`); phase tables below are not kept up to date.


**Working title:** *When Stronger Models Know Less Together: Higher-Order Dependence and Knowledge Preservation in LLM Ensembles*
**Target:** ACL 2027, special theme (Homogenization and Knowledge Collapse), long paper. Effort share: ~60%.

**Core question:** Can we build LLM ensembles that keep minority knowledge and avoid collective failure, rather than only maximising average accuracy?

**Novelty claim we have to earn:** pairwise correlation (Kim et al. 2025), copula dependence (Correlation Mirage), epistemic diversity (Wright et al.), and complementarity-based selection (Complementary-MoA, RL-Focal, DFPE) are all taken. What's left for us: (a) higher-order joint failure *beyond what a pairwise-moment model predicts*, (b) group-robust selection that holds up when calibration labels for rare groups are sparse, and (c) splitting ensemble error into knowledge *unavailability* and knowledge *suppression*.

---

## 0. Data model (everything runs on top of this)

A single long-format table per benchmark, written as parquet to `data/processed/<bench>.parquet`:

| column | meaning |
|---|---|
| `qid` | question id (translations of one question share a `qid_group`) |
| `qid_group` | grouping key for grouped splits (translation clusters, source item) |
| `model` | model id |
| `family` | base-model family (Llama, Qwen, Mistral, GPT, Claude, Gemma, …) — needed for E6 |
| `answer` | extracted answer (MC letter / normalised string) |
| `correct` | 0/1 |
| `group` | knowledge group (language, region, subject, culture) |
| `cost` | per-call cost or token count, where known |

Derived objects (`src/kpes/data.py`):
- `A ∈ {0,1}^{n×M}` correctness matrix, `E = 1 − A`
- `answers ∈ Σ^{n×M}` for the aggregation experiments
- `g ∈ G^n` group labels, `c ∈ R^M` costs

## 1. Module layout (`src/kpes/`)

| module | contents | status |
|---|---|---|
| `dependence.py` | `collective_failure` R(S), amplification A(S), `pairwise_maxent_failure` (Ising/iterative scaling over 2^k states), excess failure vs pairwise | **started** (R, A, maxent; tested on the counterexample) |
| `data.py` | loaders: Kim et al. HELM/HF MMLU, LLMRouterBench JSON, RouterBench pkl, CulturalBench, BLEnD, Global-MMLU → long table | todo |
| `select/baselines.py` | top-k accuracy, random, pairwise error-diversity, greedy max-coverage, exact enumeration / MIP (KPES-1) | todo |
| `select/competitors.py` | Complementary-MoA greedy selection, DFPE, Krause Saturate, CVaR-submodular (Maehara / Wilder) | todo |
| `select/robust.py` | KPES-2 (group CVaR / worst-group), KPES-3 (UCB-style `R̂_g + b_g`, hierarchical shrinkage, bootstrap) | todo |
| `aggregate.py` | majority vote, weighted vote, CoRE-style consistency, dependence-adjusted vote, KPES-4 minority-aware verifier | todo |
| `decompose.py` | error = unavailability + suppression, by group | todo |
| `stats.py` | question-level paired bootstrap, grouped splits, family-aware CIs | todo |
| `infer/` | (Stage 2) vLLM / API runner for fresh inference with caching | todo |

Experiments live in `experiments/eNN_<name>.py`, each writing to `experiments/results/eNN/` (gitignored) and a small summary json (tracked).

## 2. Phases and go/no-go

### Phase 1 — Cached-output discovery (CPU only, ~1–2 weeks)
| step | task | output |
|---|---|---|
| P3.1 ✅ (2026-11-28; HELM part done, see notes/e01_results.md) | Load and validate Kim et al. matrices (`external/llm_correlated_errors_public/data/helm`, `hugging_face`) and LLMRouterBench (`python -I scripts/fetch_data.py llmrouterbench`). Reproduce one headline number from Kim et al. (agreement-when-both-wrong) as a loader sanity check. | `data/processed/*.parquet`, `notes/data_audit.md` |
| P3.2 | Baselines: top-k, random, pairwise-diverse, greedy max-coverage, exact enumeration for k ∈ {2,3,5,8}. | E2 table |
| P3.3 (E1 done: pairwise *over*-predicts, see notes/e01_results.md) | **E1/E3:** for every subset (or a large random sample), compare empirical R(S) with (i) independence and (ii) the pairwise max-ent model. Match subsets on mean accuracy and mean pairwise correlation, then test whether the remaining higher-order term predicts end-to-end ensemble accuracy. | excess-failure distribution plot |
| P3.4 | **E4:** worst-group coverage objective vs ordinary greedy coverage (groups = MMLU subject, region, language). | E4 table |
| P3.5 | Held-out questions (grouped split) and held-out datasets. | generalisation table |

**Go/no-go after Phase 1:** go if (a) the pairwise-max-ent model underestimates R(S) by a meaningful margin on real pools (e.g. median excess ≥ 20% relative at k = 5, CI excludes 0), **or** (b) robust selection improves worst-group coverage by ≥ 3 pp at ≤ 1 pp average cost over Complementary-MoA-style greedy. If neither holds, pivot the hypothesis (e.g. to the suppression decomposition) rather than forcing it.

### Phase 2 — Reproduce the closest competitors (overlaps Phase 1)
Order: Complementary-MoA greedy (closest, simplest) → DFPE → Krause Saturate → CVaR-submodular → RL-Focal (most engineering; check for released code first). Record any deviations from each paper in `notes/reproduction_log.md`.

### Phase 3 — Controlled cultural / linguistic evaluation (GPU or API)
- P3.6 pilot: CulturalBench (1,696 Qs), 12 models from ≥ 5 base families, ~20k calls.
- Full run: 12–20 models × CulturalBench + BLEnD + Global-MMLU subsets (~36k+ responses). Keep base and instruct checkpoints where both exist (needed for E10).
- Cache every raw generation and keep the prompt templates under version control.

### Phase 4 — Methods
KPES-1 → KPES-2 → KPES-3 (the main methodological bet: avoid choosing models whose complementarity is a small-sample artefact) → KPES-4 (aggregation). Start KPES-4 with a lightweight statistical aggregator and only add an LLM judge if that fails.

### Phase 5 — Full experiment matrix (E1–E10)
| ID | experiment | data |
|---|---|---|
| E1 | pairwise vs higher-order dependence | all cached |
| E2 | accuracy-selected vs coverage-selected | all |
| E3 | matched on accuracy + pairwise corr | all |
| E4 | group-robust vs average-risk | cultural + MMLU subjects |
| E5 | vary calibration size n_cal ∈ {50,100,250,500,1000,…} | all |
| E6 | hold out model families | all |
| E7 | hold out groups / datasets | cultural |
| E8 | majority vote vs dependence-aware verification | Stage 3 subset |
| E9 | matched cost and ensemble size | all |
| E10 | base vs instruct (only where both checkpoints exist) | Stage 2 |

**Stats protocol:** question-level paired bootstrap (≥ 2,000 resamples), grouped by `qid_group`; report 95% CIs; always keep oracle coverage and end-to-end accuracy apart.

**Internal targets (not promises):** 15–25% relative collective-failure reduction vs the strongest matched-budget baseline; +3–5 pp worst-group oracle coverage; +2–4 pp actual worst-group accuracy; ≤ 1 pp average-accuracy loss; ≥ 3 benchmark families; k ∈ {2,3,5,8}.

## 3. Immediate next actions
1. `uv sync` and run `uv run pytest`.
2. `python -I scripts/fetch_data.py llmrouterbench routerbench culturalbench` (check sizes first; Global-MMLU is large).
3. Write `data.py` loaders for the Kim et al. HELM MMLU table, then run E1 on it end to end before touching any other dataset.
4. Read Complementary-MoA §3 and write `select/competitors.py::complementary_moa_greedy`.

## Writing and figures (all ACL-27 papers)
Follow [../STYLE.md](../STYLE.md):
- **Prose:** goes through the academic-humanizer pass (audit, rewrite, change log; numbers, cites and run IDs untouched).
- **Figures:** use the figures4papers house style through the vendored `figures/figstyle.py`. Process and component figures follow its *Miscellaneous* schematics: tinted components, block arrows, dashed side signals, lettered panels.
