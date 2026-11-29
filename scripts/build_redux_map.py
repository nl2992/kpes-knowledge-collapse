"""Map HELM MMLU questions to MMLU-Redux 2.0 label-quality annotations.

1. For each subject, fetch one HELM scenario_state.json (question text per instance id).
2. Download MMLU-Redux 2.0 (HF edinburgh-dawg/mmlu-redux-2.0).
3. Match on normalised question text within subject.
Output: data/processed/mmlu_redux_map.parquet with qid, error_type, ok (error_type == "ok").
Usage: uv run python -I scripts/build_redux_map.py
"""
import gzip
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd
import pyarrow as pa
from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "data" / "raw" / "helm_mmlu" / "runs"
STATE = ROOT / "data" / "raw" / "helm_mmlu" / "scenario_state"
BUCKET = "https://storage.googleapis.com/crfm-helm-public/mmlu/benchmark_output/runs"


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def get(url):
    req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        return gzip.decompress(data) if r.headers.get("Content-Encoding") == "gzip" else data


# 1. question text per (subject, instance_id)
STATE.mkdir(parents=True, exist_ok=True)
rows, done = [], set()
for f in sorted(RUNS.glob("*/*.json")):
    model, subject = f.stem.split("__")
    if subject in done:
        continue
    runv = f.parent.name
    cache = STATE / f"{subject}.json"
    if not cache.exists():
        run = f"mmlu:subject={subject},method=multiple_choice_joint,model={model},eval_split=test,groups=mmlu_{subject}"
        try:
            cache.write_bytes(get(f"{BUCKET}/{runv}/{urllib.parse.quote(run)}/scenario_state.json"))
        except Exception as e:  # noqa: BLE001
            print("fail", subject, model, e)
            continue
    st = json.loads(cache.read_bytes())
    for s in st["request_states"]:
        if s.get("train_trial_index", 0) == 0:
            rows.append((subject, s["instance"]["id"], s["instance"]["input"]["text"]))
    done.add(subject)
helm = pd.DataFrame(rows, columns=["subject", "instance_id", "question"]).drop_duplicates(["subject", "instance_id"])
helm["key"] = helm.subject + "|" + helm.question.map(norm)
print(f"HELM: {len(helm)} questions over {helm.subject.nunique()} subjects")

# 2. MMLU-Redux 2.0
red_dir = ROOT / "data" / "raw" / "mmlu_redux"
snapshot_download("edinburgh-dawg/mmlu-redux-2.0", repo_type="dataset", local_dir=red_dir)
parts = []
for p in red_dir.glob("*/*.arrow"):  # HF save_to_disk layout: <subject>/data-*.arrow
    with pa.memory_map(str(p)) as src:
        df = pa.ipc.open_stream(src).read_all().to_pandas()
    df["subject"] = p.parent.name
    parts.append(df)
red = pd.concat(parts, ignore_index=True)
red["key"] = red.subject + "|" + red.question.map(norm)
print(f"Redux: {len(red)} rows, {red.subject.nunique()} subjects; error types:\n{red.error_type.value_counts()}")

# 3. join
m = helm.merge(red[["key", "error_type"]].drop_duplicates("key"), on="key", how="inner")
m["qid"] = m.subject + "/" + m.instance_id
m["ok"] = m.error_type == "ok"
out = ROOT / "data" / "processed" / "mmlu_redux_map.parquet"
m[["qid", "error_type", "ok"]].to_parquet(out, index=False)
print(f"matched {len(m)} questions ({m.ok.mean():.1%} ok) -> {out}")
