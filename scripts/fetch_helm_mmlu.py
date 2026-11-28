"""Rebuild question-level HELM MMLU predictions (the data behind Kim et al. 2025).

The repo's LFS copy (all_mmlu_data_limitedcols.csv) is gone from GitHub (LFS 404),
so we pull per-run `display_predictions.json` files from HELM's public GCS bucket.

Output: data/raw/helm_mmlu/predictions.parquet with columns
  model, subject, runv, instance_id, predicted, correct
Usage: python -I scripts/fetch_helm_mmlu.py
"""
from __future__ import annotations

import gzip
import json
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "helm_mmlu"
CACHE = OUT / "runs"
BUCKET = "https://storage.googleapis.com/crfm-helm-public"
RUNVS = [f"v1.{i}.0" for i in range(0, 20)]
RUN_RE = re.compile(r"mmlu:subject=([^,]+),method=multiple_choice_joint,model=([^,]+),eval_split=test,groups=([^/]+)/$")


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        return gzip.decompress(data) if r.headers.get("Content-Encoding") == "gzip" else data


def list_runs(runv: str) -> list[tuple[str, str, str, str]]:
    """All (runv, subject, model, run_dir) under a HELM MMLU release, following pagination."""
    prefix = f"mmlu/benchmark_output/runs/{runv}/mmlu:"
    runs, marker = [], ""
    while True:
        q = urllib.parse.urlencode({"prefix": prefix, "delimiter": "/", "marker": marker})
        xml = _get(f"{BUCKET}?{q}").decode()
        prefixes = re.findall(r"<Prefix>([^<]+)</Prefix>", xml)[1:]  # first one echoes the query
        for p in prefixes:
            m = RUN_RE.search(p)
            if m:
                runs.append((runv, m.group(1), m.group(2), p))
        nxt = re.search(r"<NextMarker>([^<]+)</NextMarker>", xml)
        if "<IsTruncated>true</IsTruncated>" not in xml:
            break
        marker = nxt.group(1) if nxt else prefixes[-1]
    return runs


def fetch_run(run) -> pd.DataFrame | None:
    runv, subject, model, run_dir = run
    cache = CACHE / runv / f"{model}__{subject}.json"
    if not cache.exists():
        try:
            data = _get(f"{BUCKET}/{urllib.parse.quote(run_dir)}display_predictions.json")
        except Exception as e:  # noqa: BLE001
            print("fail", run_dir, e)
            return None
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(data)
    preds = json.loads(cache.read_bytes())
    preds = [p for p in preds if p.get("train_trial_index", 0) == 0]
    return pd.DataFrame({
        "model": model, "subject": subject, "runv": runv,
        "instance_id": [p["instance_id"] for p in preds],
        "predicted": [p.get("predicted_text", "").strip() for p in preds],
        "correct": [int(p["stats"].get("exact_match", 0)) for p in preds],
    })


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(8) as ex:
        runs = [r for rs in ex.map(list_runs, RUNVS) for r in rs]
    print(f"{len(runs)} runs listed across {len({r[0] for r in runs})} releases")
    # If a (model, subject) appears in several releases, keep the latest release.
    latest = {}
    for r in runs:
        key = (r[2], r[1])
        if key not in latest or int(r[0].split(".")[1]) > int(latest[key][0].split(".")[1]):
            latest[key] = r
    with ThreadPoolExecutor(16) as ex:
        frames = [f for f in ex.map(fetch_run, latest.values()) if f is not None]
    df = pd.concat(frames, ignore_index=True)
    df.to_parquet(OUT / "predictions.parquet", index=False)
    print(df.groupby("model").size().describe())
    print(f"{df.model.nunique()} models, {df.subject.nunique()} subjects, {len(df)} rows")


if __name__ == "__main__":
    main()
