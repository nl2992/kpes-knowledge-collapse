"""E61 analysis exactly as reports/upgrade_v3/e61_protocol.md. Run ONCE. Writes experiments/e61_analysis.json."""
import itertools, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pyarrow.parquet  # noqa: F401
import e48_score as S
ROOT = S.ROOT; PERMS = list(itertools.permutations(range(4)))
cfg = json.load(open(ROOT / "experiments/e47_frozen_config.json")); T = np.array(cfg["temperatures_dev_fit"])
order = ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B", "Llama-3.1-8B-Instruct-bnb-4bit"]
df = S.build_df().set_index("item_id", drop=False); items = (ROOT / "experiments/e61_items.txt").read_text().split("\n"); assert len(items) == 400
assert not set(items) & set((ROOT / 'experiments/e59_items.txt').read_text().split('\n'))
y = np.array([int(a) if not isinstance(a, str) else "ABCD".index(a) for a in df.loc[items].answer]); cl = df.loc[items].cluster.values; n = 400
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
base = {m: json.load(open(ROOT / f"experiments/results/e48/{m}.json")) for m in order}; new = {m: json.load(open(ROOT / f"experiments/results/e61/{m}.json")) for m in order}
LO = np.zeros((24, 4, n, 4))  # permutation, model, item, original option -> logit
for mi, m in enumerate(order):
    LO[0, mi] = np.array([base[m][i] for i in items])
    for pi in range(1, 24):
        d = np.array([new[m][f"{i}|{pi}"] for i in items])
        for j in range(4): LO[pi, mi, :, PERMS[pi][j]] = d[:, j]
LP = np.stack([np.stack([lsm(LO[p, m] / T[m]) for m in range(4)], 0) for p in range(24)], 0)  # (24,4,n,4)
u, inv = np.unique(cl, return_inverse=True); k = len(u); W = np.random.default_rng(5).multinomial(k, np.ones(k) / k, size=2000).astype(float)  # (B,k)
def clsum(v): return W @ np.bincount(inv, weights=v, minlength=k)  # (B,)
def account(pred_pool, member_correct):
    pool_ok = pred_pool == y; anyc = member_correct.any(0); un = (~anyc).astype(float); sup = (anyc & ~pool_ok).astype(float); return un, sup
def share_ci(un, sup):  # (24, n) arrays per permutation -> shares point and draws
    pt = sup.sum(1) / np.maximum(un.sum(1) + sup.sum(1), 1e-9); dr = np.stack([clsum(sup[p]) / np.maximum(clsum(un[p]) + clsum(sup[p]), 1e-9) for p in range(24)], 0); return pt, dr
res = {}
for label, pool_of in [("pool_logprob_sum_4models", lambda p: LP[p].sum(0).argmax(1)), ("plurality_3_small", None)]:
    UN = np.zeros((24, n)); SU = np.zeros((24, n))
    for p in range(24):
        mem = np.stack([LO[p, m].argmax(1) == y for m in range(4)], 0)
        if pool_of is not None: pr = pool_of(p); un, sup = account(pr, mem)
        else:
            sc = np.zeros((n, 4))
            for m in range(3):
                for o in range(4): sc[:, o] += (LO[p, m].argmax(1) == o) * (1.0 + 0.5 ** (m + 1) / 4)  # tie-break by member order Qwen, Phi, SmolLM3 (protocol)
            pr = sc.argmax(1); un, sup = account(pr, mem[:3])
        UN[p] = un; SU[p] = sup
    pt, dr = share_ci(UN, SU); D_pt = float(pt.mean() - pt[0]); D_dr = dr.mean(0) - dr[0]
    res[label] = {"identity_share": float(pt[0]), "perm_mean_share": float(pt.mean()), "perm_min_share": float(pt.min()), "perm_max_share": float(pt.max()), "D_pp": 100 * D_pt, "D_ci95_pp": [100 * float(np.percentile(D_dr, 2.5)), 100 * float(np.percentile(D_dr, 97.5))], "identity_unavailable_n": int(UN[0].sum()), "identity_suppressed_n": int(SU[0].sum()), "perm_mean_unavailable_n": float(UN.sum(1).mean()), "perm_mean_suppressed_n": float(SU.sum(1).mean())}
    lo, hi = res[label]["D_ci95_pp"]; res[label]["robust_within_5pp"] = bool(lo > -5 and hi < 5)
acc = {}; letters = {}
for mi, m in enumerate(order):
    a = [float((LO[p, mi].argmax(1) == y).mean()) for p in range(24)]
    disp = np.zeros(4)
    for p in range(24):
        pred_orig = LO[p, mi].argmax(1); pos = np.array([PERMS[p].index(o) for o in pred_orig]); disp += np.bincount(pos, minlength=4)
    avg = LP[:, mi].mean(0).argmax(1)
    acc[m] = {"identity": a[0], "perm_mean": float(np.mean(a)), "perm_min": float(min(a)), "perm_max": float(max(a)), "perm_averaged_member": float((avg == y).mean())}; letters[m] = (disp / disp.sum()).round(4).tolist()
out = {"n_items": n, "n_clusters": int(k), "items_sha256_note": "see e59_score.log", "suppression_accounting": res, "per_model_accuracy": acc, "displayed_letter_share_A_to_D": letters, "new_passes": 36800}
(ROOT / "experiments/e61_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
