"""E49 analysis, exactly as reports/upgrade_v3/confirmation_protocol_e49.md. Run ONCE after all four models are scored. Writes experiments/e49_analysis.json."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e49_score as S
ROOT = S.ROOT; cfg = json.load(open(ROOT / "experiments/e47_frozen_config.json")); df = S.build_df()
order = ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B", "Llama-3.1-8B-Instruct-bnb-4bit"]
L = np.stack([np.array([json.load(open(ROOT / f"experiments/results/e49/{m}.json"))[i] for i in df.item_id]) for m in order], 1)
y = np.array([int(a) if not isinstance(a, str) else "ABCD".index(a) for a in df.answer]); n = len(y); T = np.array(cfg["temperatures_dev_fit"]); tau = cfg["tau_conf_quantile_0.5_of_dev"]
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
lp = np.stack([lsm(L[:, m] / T[m]) for m in range(4)], 1); conf = np.exp(lp[:, 3]).max(1); q = conf < tau
anchor = L[:, 3].argmax(1); full = lp.sum(1).argmax(1); casc = np.where(q, full, anchor); pa3 = lp[:, :3].sum(1).argmax(1)
votes = np.zeros((n, 4)); 
for m in range(3): votes[np.arange(n), L[:, m].argmax(1)] += 1
plur3 = (votes + 1e-3 * np.exp(lp[:, :3]).sum(1)).argmax(1)
rq = np.random.default_rng(47).random(n) < q.mean(); rand = np.where(rq, full, anchor)
ok = {k: (v == y).astype(float) for k, v in dict(anchor=anchor, full=full, cascade=casc, probavg3=pa3, plurality3=plur3, random_cascade=rand).items()}
cl = df.cluster.values; lang = df.language.values; u = np.unique(cl); ix = {g: np.flatnonzero(cl == g) for g in u}; rb = np.random.default_rng(5)
boots = [np.concatenate([ix[g] for g in rb.choice(u, len(u))]) for _ in range(2000)]
def ci(f, lev=95):
    r = [f(s) for s in boots]; a = (100 - lev) / 2; return [100 * float(np.percentile(r, a)), 100 * float(np.percentile(r, 100 - a))]
def diff(a, b, sel=None):
    d = ok[a] - ok[b]; m = np.ones(n, bool) if sel is None else sel; return d, m
def contrast(a, b, lev, sel=None):
    d, m = diff(a, b, sel); mu = 100 * float(d[m].mean()); r = [d[s][m[s]].mean() for s in boots]; al = (100 - lev) / 2
    return {"mean_pp": mu, "ci": [100 * float(np.percentile(r, al)), 100 * float(np.percentile(r, 100 - al))], "level": lev}
cs = (df.cultural_sensitivity_label.astype(str).values == "CS")
out = {"n": n, "n_clusters": int(len(u)), "query_rate": float(q.mean()), "cost_rel_full": float((8.0 + q.mean() * 9.8) / 17.8), "acc_pct": {k: 100 * float(v.mean()) for k, v in ok.items()},
       "P1_cascade_minus_anchor": contrast("cascade", "anchor", 95), "cascade_minus_random_cascade": contrast("cascade", "random_cascade", 95),
       "cascade_minus_probavg3": contrast("cascade", "probavg3", 95), "cascade_minus_plurality3": contrast("cascade", "plurality3", 95), "cascade_minus_full_pool": contrast("cascade", "full", 95),
       "CS_cascade_minus_anchor": contrast("cascade", "anchor", 95, cs), "CA_cascade_minus_anchor": contrast("cascade", "anchor", 95, ~cs),
       "per_language_acc_pct": {l: {k: 100 * float(ok[k][lang == l].mean()) for k in ("anchor", "cascade", "full")} for l in np.unique(lang)}}
p1 = out["P1_cascade_minus_anchor"]; out["P1_label"] = "success" if (p1["ci"][0] > 0 and p1["mean_pp"] >= 1.0) else ("directionally_consistent" if p1["mean_pp"] > 0 else "inconclusive_or_negative"); out["non_replication_of_E48_(upper<1.39)"] = bool(p1["ci"][1] < 1.39)
(ROOT / "experiments/e49_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
