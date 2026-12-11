"""E54 analysis exactly as reports/upgrade_v3/e54_free_form_protocol.md. Run once after all 5 models are generated. Writes experiments/e54_analysis.json."""
import json, re, sys, collections
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e16_pilot import norm  # noqa: E402
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "data/raw/blend/e54"; df = pd.read_json(ROOT / "data/raw/blend/e16_pilot/sample.json")
ORDER = ["Qwen2.5-7B-Instruct-bnb-4bit", "Llama-3.1-8B-Instruct-bnb-4bit", "Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B"]; SMALL = ORDER[2:]; STRONG = ORDER[:2]
G = {m: json.load(open(OUT / f"{m}.json", encoding="utf-8")) for m in ORDER}; n = len(df)
def first(g): g = g.strip(); return g.split("\n")[0].strip() if g else ""
def cls(g): return norm(re.split(r"[。.!?]", first(g))[0])
def contained(g, gold):
    s = norm(first(g)); return bool(s) and any((a in s) if not a.isascii() or not re.fullmatch(r"\w+", a) else bool(re.search(rf"(?<!\w){re.escape(a)}(?!\w)", s)) for a in gold if a and not a.isdigit())
M = np.zeros((n, 5), bool); C = np.zeros((n, 5), bool); K = [[None] * 5 for _ in range(n)]
for i, r in enumerate(df.itertuples()):
    gold = set(r.gold)
    for j, m in enumerate(ORDER):
        g = G[m][f"{r.country}|{r.id}"]["gen"]; k = cls(g); K[i][j] = k; M[i, j] = bool(k) and k in gold; C[i, j] = contained(g, gold)
def plural(idx):
    ok = np.zeros(n, bool)
    for i in range(n):
        cnt = collections.Counter(K[i][j] for j in idx if K[i][j]); 
        if not cnt: continue
        top = max(cnt.values()); win = next(K[i][j] for j in idx if K[i][j] and cnt[K[i][j]] == top)  # tie: first member in ORDER
        ok[i] = bool(M[i, [j for j in idx if K[i][j] == win][0]])
    return ok
tid = np.array([int(str(x).rsplit("-", 1)[-1]) for x in df.id])  # clusters by numeric template id (ids repeat across countries; results keyed country|id); u, inv = np.unique(tid, return_inverse=True); k = len(u); W = np.random.default_rng(54).multinomial(k, np.ones(k) / k, size=2000).astype(float); cnt_ = np.bincount(inv, minlength=k).astype(float)
def ci(v): r = (W @ np.bincount(inv, weights=v.astype(float), minlength=k)) / (W @ cnt_); return [100 * float(np.percentile(r, 2.5)), 100 * float(np.percentile(r, 97.5))]
def pool(idx, nm):
    cov = M[:, idx].any(1); pl = plural(idx); wrong = ~pl; sup = cov & wrong; un = ~cov
    return {"members": [ORDER[j] for j in idx], "coverage": 100 * float(cov.mean()), "coverage_ci": ci(cov), "plurality_acc": 100 * float(pl.mean()), "plurality_ci": ci(pl), "best_single": 100 * float(M[:, idx].mean(0).max()),
            "suppression_share_of_plurality_error": 100 * float(sup.sum() / max(wrong.sum(), 1)), "unavailability_share_of_plurality_error": 100 * float(un.sum() / max(wrong.sum(), 1)), "n_wrong": int(wrong.sum()), "n_suppressed": int(sup.sum()), "n_unavailable": int(un.sum())}
out = {"n": n, "per_model_strict_match_pct": {m: 100 * float(M[:, j].mean()) for j, m in enumerate(ORDER)}, "per_model_contain_secondary_pct": {m: 100 * float(C[:, j].mean()) for j, m in enumerate(ORDER)},
       "per_model_truncated_pct": {m: 100 * float(np.mean([G[m][f"{c}|{i}"]["truncated"] for c, i in zip(df.country, df.id)])) for m in ORDER}, "per_model_empty_pct": {m: 100 * float(np.mean([not first(G[m][f"{c}|{i}"]["gen"]) for c, i in zip(df.country, df.id)])) for m in ORDER},
       "per_country_strict_any_model_pct": {c: 100 * float(M[(df.country == c).values].any(1).mean()) for c in sorted(df.country.unique())},
       "per_country_pooled_plurality_pct": {c: 100 * float(plural(list(range(5)))[(df.country == c).values].mean()) for c in sorted(df.country.unique())},
       "pool_all5": pool(list(range(5)), "all5"), "pool_small3": pool([2, 3, 4], "small3"), "pool_strong2": pool([0, 1], "strong2")}
ok4 = sum(out["per_model_strict_match_pct"][m] >= 10 for m in ORDER) >= 4; zero = sum(v == 0 for v in out["per_country_pooled_plurality_pct"].values()); out["validity_gate"] = {"models_ge_10pct": int(sum(out["per_model_strict_match_pct"][m] >= 10 for m in ORDER)), "countries_at_zero_pooled": int(zero), "passed": bool(ok4 and zero < 3)}
(ROOT / "experiments/e54_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
