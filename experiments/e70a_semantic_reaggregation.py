"""E70A: semantic re-aggregation of the E65 free-form answers (reports/upgrade_v4/e70a_protocol.md, frozen before running).
Reads the git-ignored BLEnD annotation folder; writes only aggregate numbers to experiments/e70a_semantic_reaggregation.json."""
import collections, json, re, sys, unicodedata
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e65_annotation as e65

OUT = e65.OUT
ORDER = e65.ORDER
STOP = {"a", "an", "the", "of", "and", "in", "to", "is"}


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(w for w in s.split() if w not in STOP)


def tri(s):
    s = f"  {s} "
    return {s[i:i + 3] for i in range(len(s) - 2)}


def similar(a, b):
    ta, tb = set(a.split()), set(b.split())
    if not ta or not tb:
        return False
    if len(ta & tb) / min(len(ta), len(tb)) >= 0.6:
        return True
    A, B = tri(a), tri(b)
    return len(A & B) / len(A | B) >= 0.5


def clusters(answers):
    """union-find over normalised answers, returns class id per answer index"""
    n = len(answers); p = list(range(n))
    def f(x):
        while p[x] != x:
            p[x] = p[p[x]]; x = p[x]
        return x
    for i in range(n):
        for j in range(i + 1, n):
            if similar(answers[i], answers[j]):
                p[f(i)] = f(j)
    return [f(i) for i in range(n)]


def main():
    folder = OUT / "filled"
    meta = json.loads((OUT / "key.json").read_text(encoding="utf-8")); rows, items = meta["rows"], meta["items"]
    people = sorted(p for p in folder.iterdir() if p.is_dir() and p.name.startswith("annotator_"))
    ann = [{r["row_id"]: r for f in sorted(p.glob("*.csv")) for r in e65.read_csv(f)} for p in people]
    adj = {r["row_id"]: r["judgment"].strip().lower() for r in e65.read_csv(folder / "adjudicated.csv")}
    final = {}
    for i in rows:
        a, b = ann[0][i]["judgment"].strip().lower(), ann[1][i]["judgment"].strip().lower()
        final[i] = a if a == b else adj[i]
    by_item = collections.defaultdict(list)
    for i in sorted(rows):
        by_item[rows[i]["item"]].append(i)
    n = len(items)
    tid = np.array([int(x.rsplit("-", 1)[-1]) for x in items]); u, inv = np.unique(tid, return_inverse=True)
    W = np.random.default_rng(54).multinomial(len(u), np.ones(len(u)) / len(u), size=2000).astype(float); size = np.bincount(inv).astype(float)
    ci = lambda v: [100 * float(np.percentile((W @ np.bincount(inv, weights=v.astype(float))) / (W @ size), q)) for q in (2.5, 97.5)]

    # per item: answers (row ids), class ids per variant, correctness per answer
    variants = ["V0_exact", "V1_normalised", "V2_auto_cluster", "V3_human_groups", "V4_oracle_correct_class"]
    C = np.zeros((n, 5), bool)
    KLS = {v: [[None] * 5 for _ in range(n)] for v in variants}
    for x, item in enumerate(items):
        ids = by_item[item]
        ans = [norm(rows[i]["answer"]) for i in ids]
        cl = clusters(ans)
        for r, i in enumerate(ids):
            ok = final[i] == "yes"
            k = {"V0_exact": i, "V1_normalised": ans[r] or i,
                 "V2_auto_cluster": ("c", cl[r]),
                 "V3_human_groups": tuple(a[i]["group"].strip() or i for a in ann),
                 "V4_oracle_correct_class": "CORRECT" if ok else i}
            for m in rows[i]["models"]:
                j = ORDER.index(m); C[x, j] = ok
                for v in variants:
                    KLS[v][x][j] = k[v]
    res = {"n_items": n, "variants": {}}
    for v in variants:
        out = {}
        for name, idx in (("all5", [0, 1, 2, 3, 4]), ("small3", [2, 3, 4]), ("strong2", [0, 1])):
            for rule in ("rep", "any"):
                ok = np.zeros(n, bool)
                for x in range(n):
                    votes = collections.Counter(KLS[v][x][j] for j in idx if KLS[v][x][j] is not None)
                    if not votes: continue
                    top = max(votes.values()); win_j = next(j for j in idx if KLS[v][x][j] is not None and votes[KLS[v][x][j]] == top)
                    win = KLS[v][x][win_j]
                    members = [j for j in idx if KLS[v][x][j] == win]
                    ok[x] = C[x, members[0]] if rule == "rep" else any(C[x, j] for j in members)
                cov = C[:, idx].any(1); wrong = ~ok; sup = cov & wrong
                out[f"{name}_{rule}"] = {"coverage_pct": 100 * float(cov.mean()), "plurality_pct": 100 * float(ok.mean()), "plurality_ci": ci(ok),
                                         "n_suppressed": int(sup.sum()), "n_wrong": int(wrong.sum()),
                                         "suppression_share_of_error_pct": 100 * float(sup.sum() / max(wrong.sum(), 1)),
                                         "n_classes_per_item": float(np.mean([len({KLS[v][x][j] for j in idx if KLS[v][x][j] is not None}) for x in range(n)]))}
        res["variants"][v] = out
    g0 = res["variants"]["V0_exact"]["all5_rep"]["plurality_pct"]; g4 = res["variants"]["V4_oracle_correct_class"]["all5_rep"]["plurality_pct"]
    g2 = res["variants"]["V2_auto_cluster"]["all5_rep"]["plurality_pct"]
    res["gap_V0_to_V4_pp"] = g4 - g0
    res["share_of_gap_recovered_by_V2"] = (g2 - g0) / (g4 - g0) if g4 > g0 else None
    res["share_of_gap_recovered_by_V3"] = (res["variants"]["V3_human_groups"]["all5_rep"]["plurality_pct"] - g0) / (g4 - g0) if g4 > g0 else None
    Path(__file__).with_suffix(".json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for v in variants:
        r = res["variants"][v]["all5_rep"]; print(v, {k: round(x, 1) if isinstance(x, float) else x for k, x in r.items() if k != "plurality_ci"})
    print(res["gap_V0_to_V4_pp"], res["share_of_gap_recovered_by_V2"], res["share_of_gap_recovered_by_V3"])


main()
