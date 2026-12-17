"""E65: human annotation of the E54 free-form answers (reports/upgrade_v3/annotation_guidelines.md).

build:  python experiments/e65_annotation.py build           -> one blind CSV per country, plus key.json
score:  python experiments/e65_annotation.py score DIR       -> DIR holds two annotator folders of filled CSVs
Post hoc: the automatic E54 results were already known when these rules were written.
"""
import collections, csv, json, random, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/raw/blend/e16_pilot/sample.json"
GEN = ROOT / "data/raw/blend/e54"
OUT = ROOT / "data/raw/blend/e54_annotation"  # git-ignored: holds BLEnD text
ORDER = ["Qwen2.5-7B-Instruct-bnb-4bit", "Llama-3.1-8B-Instruct-bnb-4bit", "Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B"]  # E54 tie order
FIELDS = ["row_id", "topic", "question", "reference_answers", "answer", "judgment", "group", "comment"]


def first(g):
    g = g.strip()
    return g.split("\n")[0].strip() if g else ""


def safe(s):  # stop spreadsheets reading model text as a formula
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def build():
    items = json.loads(SRC.read_text(encoding="utf-8"))
    items = items if isinstance(items, list) else [dict(zip(items, v)) for v in zip(*(c.values() for c in items.values()))]
    gen = {m: json.loads((GEN / f"{m}.json").read_text(encoding="utf-8")) for m in ORDER}
    (OUT / "sheets").mkdir(parents=True, exist_ok=True)
    rng, key, sheets = random.Random(65), {}, collections.defaultdict(list)
    for r in items:
        item = f"{r['country']}|{r['id']}"
        by_answer = collections.defaultdict(list)
        for m in ORDER:
            a = first(gen[m][item]["gen"])
            if a:  # empty outputs are wrong and cast no vote, as in E54
                by_answer[a].append(m)
        answers = sorted(by_answer)
        rng.shuffle(answers)
        for n, a in enumerate(answers, 1):
            row_id = f"{item}|{n}"
            key[row_id] = {"item": item, "models": by_answer[a], "answer": a}
            sheets[r["country"]].append({"row_id": row_id, "topic": r["topic"], "question": r["question"],
                                         "reference_answers": " / ".join(map(str, r["gold"])), "answer": safe(a),
                                         "judgment": "", "group": "", "comment": ""})
    for country, rows in sheets.items():
        write_csv(OUT / "sheets" / f"{country}.csv", FIELDS, rows)
    (OUT / "key.json").write_text(json.dumps({"items": [f"{r['country']}|{r['id']}" for r in items], "rows": key}, ensure_ascii=False), encoding="utf-8")
    print(f"{len(items)} items, {len(key)} rows, {len(sheets)} sheets -> {OUT}")


def kappa(a, b):
    a, b = np.array(a), np.array(b)
    po = float((a == b).mean())
    pe = sum(float((a == c).mean()) * float((b == c).mean()) for c in set(a) | set(b))
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def score(folder):
    folder = Path(folder)
    meta = json.loads((OUT / "key.json").read_text(encoding="utf-8"))
    rows, items = meta["rows"], meta["items"]
    people = sorted(p for p in folder.iterdir() if p.is_dir())
    assert len(people) == 2, f"need exactly two annotator folders, found {len(people)}"
    ann = []
    for p in people:
        got = {r["row_id"]: r for f in sorted(p.glob("*.csv")) for r in read_csv(f)}
        assert set(got) == set(rows), f"{p.name}: {len(set(rows) - set(got))} rows missing, {len(set(got) - set(rows))} unknown"
        for r in got.values():
            r["judgment"] = r["judgment"].strip().lower()
            assert r["judgment"] in ("yes", "no", "unsure"), f"{p.name}: {r['row_id']} judgment {r['judgment']!r}"
        ann.append(got)
    ids = sorted(rows)
    agree = {"percent": 100 * float(np.mean([ann[0][i]["judgment"] == ann[1][i]["judgment"] for i in ids])),
             "cohen_kappa": kappa([ann[0][i]["judgment"] for i in ids], [ann[1][i]["judgment"] for i in ids]),
             "kappa_by_country": {c: kappa(*[[a[i]["judgment"] for i in ids if i.startswith(c + "|")] for a in ann])
                                  for c in sorted({i.split("|")[0] for i in ids})}}
    final = {i: ann[0][i]["judgment"] for i in ids}
    differ = [i for i in ids if ann[0][i]["judgment"] != ann[1][i]["judgment"]]
    adj = folder / "adjudicated.csv"
    decided = {r["row_id"]: r["judgment"].strip().lower() for r in read_csv(adj)} if adj.exists() else {}
    if any(decided.get(i) not in ("yes", "no", "unsure") for i in differ):
        write_csv(folder / "disagreements.csv", ["row_id", "answer", "first", "second", "judgment"],
                  [{"row_id": i, "answer": safe(rows[i]["answer"]), "first": ann[0][i]["judgment"], "second": ann[1][i]["judgment"], "judgment": decided.get(i, "")} for i in differ])
        sys.exit(f"{len(differ)} disagreements. Fill the judgment column of {folder / 'disagreements.csv'}, save it as adjudicated.csv, rerun.")
    final.update({i: decided[i] for i in differ})

    by_item = collections.defaultdict(list)
    for i in ids:
        by_item[rows[i]["item"]].append(i)
    n = len(items)
    tid = np.array([int(x.rsplit("-", 1)[-1]) for x in items])  # E54 clusters: numeric template id
    u, inv = np.unique(tid, return_inverse=True)
    W = np.random.default_rng(54).multinomial(len(u), np.ones(len(u)) / len(u), size=2000).astype(float)
    size = np.bincount(inv).astype(float)

    def ci(v):
        r = (W @ np.bincount(inv, weights=v.astype(float))) / (W @ size)
        return [100 * float(np.percentile(r, q)) for q in (2.5, 97.5)]

    def results(correct_labels):
        C = np.zeros((n, 5), bool)
        K = [[None] * 5 for _ in range(n)]
        for x, item in enumerate(items):
            for i in by_item[item]:
                # two answers are one vote class only if BOTH annotators grouped them together
                g = tuple(a[i]["group"].strip() or i for a in ann)
                for m in rows[i]["models"]:
                    j = ORDER.index(m)
                    K[x][j], C[x, j] = g, final[i] in correct_labels
        out = {"per_model_accuracy_pct": {m: 100 * float(C[:, j].mean()) for j, m in enumerate(ORDER)}}
        for name, idx in (("all5", [0, 1, 2, 3, 4]), ("small3", [2, 3, 4]), ("strong2", [0, 1])):
            ok = np.zeros(n, bool)
            for x in range(n):
                votes = collections.Counter(K[x][j] for j in idx if K[x][j])
                if votes:
                    top = max(votes.values())
                    win = next(K[x][j] for j in idx if K[x][j] and votes[K[x][j]] == top)
                    ok[x] = any(C[x, j] for j in idx if K[x][j] == win)  # a class is correct if any answer in it is
            cov = C[:, idx].any(1)
            sup, wrong = cov & ~ok, ~ok
            out[name] = {"coverage_pct": 100 * float(cov.mean()), "coverage_ci": ci(cov), "plurality_pct": 100 * float(ok.mean()), "plurality_ci": ci(ok),
                         "n_wrong": int(wrong.sum()), "n_suppressed": int(sup.sum()), "n_unavailable": int((~cov).sum()),
                         "suppression_share_of_error_pct": 100 * float(sup.sum() / max(wrong.sum(), 1))}
        return out

    res = {"annotators": [p.name for p in people], "agreement": agree, "n_adjudicated": len(differ),
           "primary_unsure_is_wrong": results(("yes",)), "sensitivity_unsure_is_correct": results(("yes", "unsure"))}
    (folder / "e65_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        build()
    elif len(sys.argv) == 3 and sys.argv[1] == "score":
        score(sys.argv[2])
    else:
        sys.exit(__doc__)
