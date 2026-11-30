"""Build data/processed/culturalbench[_country]_bench.npz from cached CulturalBench-Easy responses.

Reads every model folder under data/raw/culturalbench/responses/<source>/<model>/:
  codex/<model>/batch_*.json   (experiments/e07_culturalbench_codex.py; {"answers": {data_idx: letter}})
  local/<model>/answers.json   (experiments/e07_culturalbench_local.py; {data_idx: letter})
A model enters the pool only if it answered >= 99% of the 1,227 questions; a missing answer is coded -1
(never votes) and counted as wrong. Groups: 9 regions (default) or the 45 countries (--by country).

Usage: uv run python -I scripts/build_culturalbench_bench.py [--by region|country]
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "culturalbench"
LET = {"A": 0, "B": 1, "C": 2, "D": 3}

REGIONS = {
    "East Asia": ["China", "Japan", "South Korea", "Hong Kong", "Taiwan"],
    "Southeast Asia": ["Philippines", "Vietnam", "Thailand", "Indonesia", "Singapore", "Malaysia"],
    "South Asia": ["India", "Bangladesh", "Nepal", "Pakistan"],
    "Middle East & N. Africa": ["Turkey", "Iran", "Lebanon", "Egypt", "Morocco", "Saudi Arabia", "Israel"],
    "Sub-Saharan Africa": ["South Africa", "Nigeria", "Zimbabwe"],
    "Western Europe": ["Spain", "Italy", "Germany", "Netherlands", "United Kingdom", "France"],
    "Eastern Europe": ["Russia", "Czech Republic", "Poland", "Ukraine", "Romania"],
    "Latin America": ["Mexico", "Argentina", "Brazil", "Chile", "Peru"],
    "N. America & Oceania": ["United States", "Canada", "Australia", "New Zealand"],
}
COUNTRY2REGION = {c: r for r, cs in REGIONS.items() for c in cs}


def load_answers() -> dict:
    out = {}
    for src in ("codex", "local"):
        for mdir in sorted((RAW / "responses" / src).glob("*")):
            ans = {}
            if src == "codex":
                for f in mdir.glob("batch_*.json"):
                    ans.update({int(k): v for k, v in json.loads(f.read_text(encoding="utf-8"))["answers"].items()})
            elif (mdir / "answers.json").exists():
                ans = {int(k): v for k, v in json.loads((mdir / "answers.json").read_text(encoding="utf-8")).items()}
            if ans:
                out[f"{mdir.name}"] = ans
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--by", choices=["region", "country"], default="region")
    a = ap.parse_args()
    df = pd.read_csv(RAW / "CulturalBench-Easy.csv").sort_values("data_idx").reset_index(drop=True)
    assert set(df.country) <= set(COUNTRY2REGION), set(df.country) - set(COUNTRY2REGION)
    answers = load_answers()
    models = [m for m, ans in answers.items() if len(ans) >= 0.99 * len(df)]
    print("pool:", len(models), "models;", "dropped (<99% answered):", sorted(set(answers) - set(models)))
    codes = np.full((len(df), len(models)), -1, dtype=np.int8)
    for j, m in enumerate(models):
        for i, idx in enumerate(df.data_idx):
            codes[i, j] = LET.get(answers[m].get(int(idx), ""), -1)
    gold = df.answer.map(LET).to_numpy().astype(np.int8)
    E = (codes != gold[:, None]).astype(np.int8)
    labels = df.country.map(COUNTRY2REGION) if a.by == "region" else df.country
    names, g = np.unique(labels.to_numpy(), return_inverse=True)
    name = "culturalbench" if a.by == "region" else "culturalbench_country"
    out = ROOT / "data" / "processed" / f"{name}_bench.npz"
    np.savez_compressed(out, E=E, codes=codes, gold=gold, g=g, group_names=names, models=np.array(models), invalid=-1)
    acc = 1 - E.mean(0)
    print("wrote", out, E.shape, "groups:", len(names))
    # Tracked pool summary (models, source, answered count, accuracy overall and per group).
    src = {m: ("codex" if (RAW / "responses" / "codex" / m).exists() else "local") for m in models}
    summ = {"bench": name, "n_questions": int(len(df)), "groups": {str(n): int((g == i).sum()) for i, n in enumerate(names)},
            "dropped_incomplete": sorted(set(answers) - set(models)),
            "models": {m: {"source": src[m], "answered": int((codes[:, j] >= 0).sum()), "accuracy": round(float(acc[j]), 4),
                           "accuracy_by_group": {str(n): round(float(1 - E[g == i, j].mean()), 4) for i, n in enumerate(names)}}
                       for j, m in enumerate(models)}}
    (ROOT / "experiments" / f"e07_pool_{name}.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    for m, x in sorted(zip(models, acc), key=lambda t: -t[1]):
        print(f"  {m:40s} {x:.3f}")


if __name__ == "__main__":
    main()
