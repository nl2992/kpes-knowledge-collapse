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
