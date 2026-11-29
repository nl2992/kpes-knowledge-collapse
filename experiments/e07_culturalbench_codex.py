"""E7: CulturalBench-Easy (1,227 four-option MCQs, 45 countries) answered by Codex-served models.

Zero marginal cost: runs through the local Codex CLI on the user's existing quota.
Each call answers one batch of BATCH questions (shuffled with a fixed seed so batches mix countries),
with low reasoning effort, a read-only sandbox in an empty directory, and a JSON output schema.
Every raw final message is cached under data/raw/culturalbench/responses/codex/<model>/batch_<i>.json;
reruns skip cached batches.

Usage: uv run python -I experiments/e07_culturalbench_codex.py --models gpt-6.1-sol gpt-5.6-luna [--limit 1] [--workers 4]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "culturalbench"
OUT = RAW / "responses" / "codex"
CODEX = Path.home() / "AppData/Local/OpenAI/Codex/bin/9e1da79431da526b/codex.exe"
BATCH = 25

SCHEMA = {
    "type": "object",
    "properties": {"answers": {"type": "array", "items": {
        "type": "object",
        "properties": {"id": {"type": "integer"}, "answer": {"type": "string", "enum": ["A", "B", "C", "D"]}},
        "required": ["id", "answer"], "additionalProperties": False}}},
    "required": ["answers"], "additionalProperties": False,
}

HEADER = (
    "This is a multiple-choice quiz about cultural knowledge. Do not run any commands, open any files, "
    "or browse. Answer from your own knowledge. For every question, give the single letter (A, B, C or D) "
    "of the best option. Answer every question, even if unsure. Return JSON only, matching the schema, "
    "with one entry per question id.\n\n"
)


def load_questions() -> pd.DataFrame:
    df = pd.read_csv(RAW / "CulturalBench-Easy.csv")
    order = np.random.default_rng(0).permutation(len(df))
    return df.iloc[order].reset_index(drop=True)


def batch_prompt(rows: pd.DataFrame) -> str:
    parts = [HEADER]
    for _, r in rows.iterrows():
        parts.append(f"id {int(r.data_idx)}: {r.prompt_question}\n"
                     f"A. {r.prompt_option_a}\nB. {r.prompt_option_b}\nC. {r.prompt_option_c}\nD. {r.prompt_option_d}\n")
    return "\n".join(parts)


def run_batch(model: str, i: int, rows: pd.DataFrame, schema_path: Path, workdir: Path) -> str:
    dest = OUT / model / f"batch_{i:03d}.json"
    if dest.exists():
        return "cached"
    dest.parent.mkdir(parents=True, exist_ok=True)
    last = workdir / f"{model}_{i}.txt"
    cmd = [str(CODEX), "exec", "-m", model, "-c", 'model_reasoning_effort="low"', "-s", "read-only",
           "--skip-git-repo-check", "--ephemeral", "-C", str(workdir), "--output-schema", str(schema_path),
           "-o", str(last), "-"]
    t0 = time.time()
    for attempt in range(3):
        p = subprocess.run(cmd, input=batch_prompt(rows), capture_output=True, text=True, encoding="utf-8",
                           timeout=900)
        if p.returncode == 0 and last.exists():
            msg = last.read_text(encoding="utf-8")
            try:
                ans = json.loads(msg)["answers"]
            except Exception:
                continue
            want = set(int(x) for x in rows.data_idx)
            got = {int(a["id"]): a["answer"] for a in ans if int(a["id"]) in want}
            dest.write_text(json.dumps({"model": model, "batch": i, "ids": sorted(want), "answers": got,
                                        "raw": msg, "seconds": round(time.time() - t0, 1)}), encoding="utf-8")
            return f"ok {len(got)}/{len(want)} in {time.time() - t0:.0f}s"
        time.sleep(5 * (attempt + 1))
    return f"FAILED rc={p.returncode} {p.stderr[-300:]}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--limit", type=int, default=None, help="only the first N batches (pilot)")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    df = load_questions()
    batches = [df.iloc[s:s + BATCH] for s in range(0, len(df), BATCH)][: a.limit]
    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        schema = work / "schema.json"
        schema.write_text(json.dumps(SCHEMA))
        jobs = [(m, i, b) for m in a.models for i, b in enumerate(batches)]
        with ThreadPoolExecutor(a.workers) as ex:
            for (m, i, _), res in zip(jobs, ex.map(lambda j: run_batch(j[0], j[1], j[2], schema, work), jobs)):
                print(m, i, res, flush=True)


if __name__ == "__main__":
    main()
