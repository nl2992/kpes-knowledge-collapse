"""E88 scorer: python experiments/e88_score_grouping.py path/to/grouping_results.csv
Re-aggregates the 200 BLEnD items with the new annotator's correctness-blind groups and reports plurality accuracy and suppression against exact, normalised and oracle merging, and a paired item bootstrap of the difference from exact merging. Writes aggregates only to experiments/e88_grouping_results.json."""
import collections, csv, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from e87_llm_equivalence import load, norm, ORDER

rows, items, final, _ = load(); key = json.load(open(ROOT / "data/raw/blend/e88_annotation/key.json", encoding="utf-8"))
grp = {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    grp[(r["item_id"], r["answer"].strip())] = r["group"].strip()
assert all(grp.get((it, a)) for it in items for a in key[it]), "unfinished items"
by = collections.defaultdict(list)
for i in sorted(rows): by[rows[i]["item"]].append(i)
n = len(items); C = np.zeros((n, 5), bool); K = {"exact": [[None] * 5 for _ in range(n)], "human_new": [[None] * 5 for _ in range(n)], "oracle": [[None] * 5 for _ in range(n)]}
for x, it in enumerate(items):
    for i in by[it]:
        ok = final[i] == "yes"
        for m in rows[i]["models"]:
            j = ORDER.index(m); C[x, j] = ok; a = rows[i]["answer"].strip()
            K["exact"][x][j] = a; K["human_new"][x][j] = grp[(it, a)]; K["oracle"][x][j] = "CORRECT" if ok else i
res = {"n_items": n}; OK = {}
for nm, KL in K.items():
    ok = np.zeros(n, bool)
    for x in range(n):
        v = collections.Counter(KL[x][j] for j in range(5) if KL[x][j] is not None)
        if not v: continue
        top = max(v.values()); wj = next(j for j in range(5) if KL[x][j] is not None and v[KL[x][j]] == top); ok[x] = C[x, next(j for j in range(5) if KL[x][j] == KL[x][wj])]
    OK[nm] = ok; sup = C.any(1) & ~ok; res[nm] = {"plurality_pct": 100 * float(ok.mean()), "suppressed": int(sup.sum())}
rg = np.random.default_rng(88); bs = []
for _ in range(5000):
    ix = rg.integers(0, n, n); bs.append(100 * (OK["human_new"][ix].mean() - OK["exact"][ix].mean()))
res["human_new_minus_exact_pp"] = {"est": 100 * float(OK["human_new"].mean() - OK["exact"].mean()), "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}
res["classes_per_item"] = {"human_new": float(np.mean([len(set(K["human_new"][x][j] for j in range(5) if K["human_new"][x][j] is not None)) for x in range(n)])), "exact": float(np.mean([len(set(K["exact"][x][j] for j in range(5) if K["exact"][x][j] is not None)) for x in range(n)]))}
Path(ROOT / "experiments/e88_grouping_results.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
