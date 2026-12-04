"""E14/E15 presentations (frozen with reports/confirmatory_protocol_v2.md): sample draw and prompt rendering.

Rotation r shows original option i at position (i + r) mod 4. Formulation f in {0, 1, 2} (see PROMPTS).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BLEND = ROOT / "external" / "BLEnD" / "evaluation" / "mc_data" / "v1.1"
SEED, PER_COUNTRY, PER_TEMPLATE = 20261205, 40, 3
SYS0 = "Answer the multiple-choice question about cultural knowledge with a single letter: A, B, C or D."
SYS1 = "Pick the option that correctly answers the question. Reply with one letter: A, B, C or D."


def build_sample() -> pd.DataFrame:
    man = pd.read_csv(ROOT / "experiments" / "blend" / "manifest.csv")
    man = man[man.split == "test"]
    rng = np.random.default_rng(SEED)
    keep = []
    for c in sorted(man.country.unique()):
        d = man[man.country == c].sort_values("mcqid")
        d = d.iloc[rng.permutation(len(d))]
        take, cnt = [], {}
        for i, r in d.iterrows():
            if cnt.get(r.template, 0) >= PER_TEMPLATE:
                continue
            cnt[r.template] = cnt.get(r.template, 0) + 1
            take.append(i)
            if len(take) == PER_COUNTRY:
                break
        assert len(take) == PER_COUNTRY, (c, len(take))
        keep.append(d.loc[take])
    return pd.concat(keep).sort_values(["country", "mcqid"]).reset_index(drop=True)


def load_rows(mcqids) -> pd.DataFrame:
    d = pd.concat([pd.read_csv(BLEND / f"mc_questions_file-{i}.csv") for i in (1, 2)], ignore_index=True)
    d = d[d.MCQID.isin(set(mcqids))].drop_duplicates("MCQID").set_index("MCQID")
    assert len(d) == len(set(mcqids))
    return d


def render(row, r: int, f: int):
    """Returns (system or None, user text, perm) where perm[j] = original option index shown at position j."""
    stem = row.prompt.split(" Without any explanation")[0].strip()
    opts = json.loads(row.choices)
    orig = [opts[k] for k in "ABCD"]
    perm = [(j - r) % 4 for j in range(4)]
    shown = [orig[p] for p in perm]
    if f == 0:
        return SYS0, stem + "\n" + "\n".join(f"{'ABCD'[j]}. {shown[j]}" for j in range(4)), perm
    if f == 1:
        return SYS1, "Question: " + stem + "\nOptions:\n" + "\n".join(f"{'ABCD'[j]}. {shown[j]}" for j in range(4)), perm
    return None, stem + "\n" + "\n".join(f"({'ABCD'[j]}) {shown[j]}" for j in range(4)) + "\nChoose the correct option and answer with its letter.", perm


if __name__ == "__main__":
    s = build_sample()
    print(len(s), s.groupby("country").size().min(), s.template.nunique())
    out = ROOT / "experiments" / "blend" / "e14_sample.csv"
    s.to_csv(out, index=False)
    print("wrote", out)
