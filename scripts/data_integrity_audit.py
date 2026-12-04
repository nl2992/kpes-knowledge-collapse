"""Data integrity audit for the LLMRouterBench loader (audit item C04). Writes reports/data_integrity_audit.json.
Per (dataset, model): source files, sha256, record count, duplicate indices, missing / non-binary scores.
Per dataset: agreement of origin_query and ground_truth across models for the same record index. All values
come from the files; nothing is typed by hand."""
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "raw" / "llmrouterbench" / "extract" / "bench-release"
files = collections.defaultdict(list)
for f in sorted(BASE.rglob("*.json")):
    rel = f.relative_to(BASE).parts
    files[("/".join(rel[:-2]), rel[-2])].append(f)
out = {"n_files": sum(map(len, files.values())), "pairs": [], "datasets": {}}
per_ds = collections.defaultdict(dict)
for (ds, m), fl in sorted(files.items()):
    sel = fl[-1]   # what the loader keeps (last in rglob order)
    recs = json.loads(sel.read_text(encoding="utf-8"))["records"]
    idx = [str(r["index"]) for r in recs]
    sc = [r.get("score") for r in recs]
    out["pairs"].append({"dataset": ds, "model": m, "n_source_files": len(fl), "source_file": str(sel.relative_to(BASE)),
                         "source_sha256": hashlib.sha256(sel.read_bytes()).hexdigest(), "n_raw_records": len(recs),
                         "n_duplicate_ids": len(idx) - len(set(idx)), "n_missing_scores": sum(s is None for s in sc),
                         "n_nonbinary_scores": sum(s is not None and float(s) not in (0.0, 1.0) for s in sc)})
    per_ds[ds][m] = {str(r["index"]): (hashlib.md5(str(r.get("origin_query")).encode()).hexdigest(), str(r.get("ground_truth"))) for r in recs}
for ds, ms in per_ds.items():
    common = set.intersection(*(set(v) for v in ms.values()))
    q_dis = sum(len({v[q][0] for v in ms.values()}) > 1 for q in common)
    g_dis = sum(len({v[q][1] for v in ms.values()}) > 1 for q in common)
    out["datasets"][ds] = {"n_models": len(ms), "n_common_indices": len(common), "n_query_text_disagreements": q_dis, "n_ground_truth_disagreements": g_dis}
s = out["pairs"]
out["summary"] = {"pairs": len(s), "pairs_with_multiple_source_files": sum(p["n_source_files"] > 1 for p in s),
                  "pairs_with_duplicate_ids": sum(p["n_duplicate_ids"] > 0 for p in s),
                  "total_missing_scores": sum(p["n_missing_scores"] for p in s), "total_nonbinary_scores": sum(p["n_nonbinary_scores"] for p in s),
                  "datasets_with_query_disagreement": sum(d["n_query_text_disagreements"] > 0 for d in out["datasets"].values()),
                  "datasets_with_ground_truth_disagreement": sum(d["n_ground_truth_disagreements"] > 0 for d in out["datasets"].values())}
(ROOT / "reports" / "data_integrity_audit.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out["summary"], indent=1))
