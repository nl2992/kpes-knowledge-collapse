"""Loaders that turn raw benchmark outputs into correctness / error matrices."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class ErrorData:
    E: np.ndarray          # (n, M) 1 = wrong
    answers: np.ndarray    # (n, M) predicted answer strings
    models: list[str]
    qids: list[str]
    groups: np.ndarray     # (n,) knowledge group per question (here: MMLU subject)

    @property
    def families(self) -> list[str]:
        return [family_of(m) for m in self.models]


def family_of(model: str) -> str:
    """Coarse base-model family from a HELM model id (org_name-version)."""
    m = model.lower()
    for key in ["llama", "qwen", "mistral", "mixtral", "gemma", "gemini", "claude", "gpt", "phi",
                "yi", "olmo", "deepseek", "palmyra", "jamba", "arctic", "command", "dbrx", "falcon"]:
        if key in m:
            return {"mixtral": "mistral"}.get(key, key)
    return m.split("_")[0]


def load_helm_mmlu(path: Path | None = None, min_coverage: float = 0.99) -> ErrorData:
    """HELM MMLU predictions -> error matrix on questions answered by every retained model.

    Models covering < min_coverage of all questions are dropped first, then questions
    missing for any retained model are dropped.
    """
    path = path or ROOT / "data" / "raw" / "helm_mmlu" / "predictions.parquet"
    df = pd.read_parquet(path)
    df["qid"] = df["subject"] + "/" + df["instance_id"]
    df = df.drop_duplicates(["model", "qid"])
    nq = df["qid"].nunique()
    cov = df.groupby("model")["qid"].nunique() / nq
    keep = cov[cov >= min_coverage].index
    df = df[df["model"].isin(keep)]
    corr = df.pivot(index="qid", columns="model", values="correct").dropna()
    ans = df.pivot(index="qid", columns="model", values="predicted").loc[corr.index, corr.columns]
    subj = df.drop_duplicates("qid").set_index("qid").loc[corr.index, "subject"].to_numpy()
    return ErrorData(
        E=(1 - corr.to_numpy()).astype(np.int8),
        answers=ans.to_numpy(),
        models=list(corr.columns),
        qids=list(corr.index),
        groups=subj,
    )


def load_llmrouterbench(base: Path | None = None, min_models_per_dataset: int = 20, pool_models: list | None = None, norm=None,
                        exclude_datasets: tuple = ()):
    """LLMRouterBench JSON results -> (E, codes, gold, groups, models) on the model pool that
    appears in every binary-scored dataset (groups = datasets). Answer codes index the
    distinct normalised prediction strings of each question; -1 = empty/unparseable."""
    import collections
    import json

    base = base or ROOT / "data" / "raw" / "llmrouterbench" / "extract" / "bench-release"
    files = collections.defaultdict(dict)
    for f in base.rglob("*.json"):
        rel = f.relative_to(base).parts
        files["/".join(rel[:-2])][rel[-2]] = f
    data = {}
    for ds, ms in files.items():
        if ds.split("/")[0] in exclude_datasets:
            continue
        if pool_models is not None:
            if not set(pool_models) <= set(ms):
                continue
            ms = {m: ms[m] for m in pool_models}
        elif len(ms) < min_models_per_dataset:
            continue
        recs = {m: json.loads(Path(f).read_text(encoding="utf-8"))["records"] for m, f in ms.items()}
        if not all(r.get("score") is None or float(r["score"]) in (0.0, 1.0) for r in next(iter(recs.values()))):
            continue  # graded (e.g. arena-hard): no silent binarisation
        data[ds] = recs
    # One split per dataset: subset splits (e.g. hle/subset_500) overlap the full split.
    best = {}
    for ds, recs in data.items():
        top, n = ds.split("/")[0], len(next(iter(recs.values())))
        if top not in best or n > best[top][1]:
            best[top] = (ds, n)
    data = {ds: data[ds] for ds, _ in best.values()}
    pool = set.intersection(*(set(r) for r in data.values()))
    models = sorted(pool)
    rows_E, rows_c, gold, groups, qids = [], [], [], [], []
    for ds in sorted(data):
        by_m = {m: {str(r["index"]): r for r in data[ds][m]} for m in models}
        common = sorted(set.intersection(*(set(v) for v in by_m.values())), key=lambda s: (len(s), s))
        for q in common:
            preds = [str(by_m[m][q].get("prediction") or "").strip() for m in models]  # full, case-sensitive
            if norm is not None:
                preds = [norm(p) for p in preds]  # sensitivity analysis only (E9 audit)
            vocab = {p: i for i, p in enumerate(dict.fromkeys(p for p in preds if p))}
            c = [vocab[p] if p else -1 for p in preds]
            e = [0 if by_m[m][q].get("score") is not None and float(by_m[m][q]["score"]) == 1.0 else 1 for m in models]  # missing score = wrong
            ok = [c[j] for j in range(len(models)) if e[j] == 0 and c[j] >= 0]
            rows_E.append(e); rows_c.append(c); gold.append(ok[0] if ok else -1)
            groups.append(ds.split("/")[0]); qids.append(f"{ds}/{q}")
    return (np.array(rows_E, dtype=np.int8), np.array(rows_c, dtype=np.int32), np.array(gold, dtype=np.int32),
            np.array(groups), models, qids)


# LLMRouterBench "flagship" pool: the proprietary / frontier models evaluated on (almost)
# every benchmark. "openrouter" is a router output, not a model, so it is excluded.
LRB_FLAGSHIP = ["claude-sonnet-4", "deepseek-r1-0528", "deepseek-v3-0324", "gemini-2.5-flash", "gemini-2.5-pro",
                "glm-4.6", "gpt-5", "gpt-5-chat", "intern-s1", "kimi-k2-0905", "qwen3-235b-a22b-2507",
                "qwen3-235b-a22b-thinking-2507"]
