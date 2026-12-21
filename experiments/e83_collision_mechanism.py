"""E83: repaired wrong-answer collision mechanism on native four-option benchmarks (HELM MMLU, CulturalBench), protocol reports/upgrade_v4/e82_protocol.md.
Observed suppression, exact expectation under independent uniform wrong-option allocation, empirical-distractor redraw, within-question permutation, random tie-breaking (exact),
and suppression by number of correct supporters m. Writes experiments/e83_collision_mechanism.json."""
import itertools, json
from pathlib import Path
import numpy as np
from e68_regime_map import vote
from e69_diagnosis_intervention import BENCH, sub
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, topk_accuracy

HERE = Path(__file__).resolve().parent
tab = [r for r in json.load(open(HERE / "e74_action_table.json"))["rows"] if r["seed"] in range(20, 25) and r["bench"] in ("helm_mmlu", "culturalbench") and r["k"] <= 5]
rng = np.random.default_rng(83); DRAWS = 20; memo = {}


def winner_is_correct(states, assign):
    """states: tuple of 'C'/'W' by rank; assign: option (0..2) for each W member in order. Plurality with ties to the best-ranked member among tied blocs."""
    blocs = {}; ai = iter(assign); lab = []
    for s in states:
        l = "C" if s == "C" else next(ai); lab.append(l); blocs[l] = blocs.get(l, 0) + 1
    top = max(blocs.values()); tied = {l for l, c in blocs.items() if c == top}
    first = next(i for i, l in enumerate(lab) if l in tied)
    return lab[first] == "C"


def exact_uniform_supp(states):
    if states in memo: return memo[states]
    if "C" not in states: memo[states] = 0.0; return 0.0
    r = states.count("W"); tot = 0; wrong = 0
    for assign in itertools.product(range(3), repeat=r):
        tot += 1; wrong += (not winner_is_correct(states, assign))
    memo[states] = wrong / tot; return memo[states]


def random_tie_supp(codes, E, gold):
    n, k = codes.shape; out = np.zeros(n)
    for i in range(n):
        cnt = {}
        for j in range(k): cnt[codes[i, j]] = cnt.get(codes[i, j], 0) + 1
        top = max(cnt.values()); tied = [c for c, v in cnt.items() if v == top]; m = cnt.get(gold[i], 0)
        out[i] = 0.0 if m == 0 else 1 - (1 / len(tied) if m == top else 0.0)
    return out


def sup(codes, E, invalid):
    k = codes.shape[1]; corr, elig = vote(codes, E, np.arange(k, dtype=float), invalid); return (elig.astype(float) - corr)


res = {}
for name in ("helm_mmlu", "culturalbench"):
    b = load_bench(BENCH[name]); cache = {}
    multi = ((b.E == 0) & (b.codes != b.gold[:, None])).any(1)                   # questions where a response is scored correct with a letter other than the stored gold (several correct letters), excluded
    print(name, 'questions excluded for several correct letters', int(multi.sum()), flush=True)
    allw = np.zeros((b.n, 4))                                                  # pool-wide wrong-answer frequencies per question for the empirical-distractor redraw
    for o in range(4): allw[:, o] = ((b.codes == o) & (b.E != 0)).sum(1)
    for k in sorted({r["k"] for r in tab if r["bench"] == name}):
        agg = {key: [] for key in ("obs", "uniform_exact", "empirical", "permuted", "random_tie")}; bym = {key: {1: [], 2: [], 3: []} for key in ("obs", "uniform_exact", "empirical")}
        for r in [x for x in tab if x["bench"] == name and x["k"] == k]:
            if r["seed"] not in cache:
                ia, ic = grouped_split(b, r["seed"]); cache[r["seed"]] = (b.subset(ia), b.subset(ic), ic)
            cal, test, ic = cache[r["seed"]]; init = np.array(r["init"]); ci = sub(cal, init); acc = 1 - ci.E.mean(0)
            S = list(topk_accuracy(Cal(ci), k)); S = [S[i] for i in np.argsort(-acc[S])]
            ti = sub(test, init); codes, E, gold = ti.codes[:, S], ti.E[:, S], ti.gold
            msk = ~multi[ic] & (ti.codes.min(1) >= 0) & (ti.codes.max(1) <= 3) & (gold >= 0) & (gold <= 3)
            codes, E, gold = codes[msk], E[msk], gold[msk]; wq = allw[ic][msk]
            # wrong-answer weights over the three wrong options (gold column removed, smoothed)
            W3 = np.zeros((len(gold), 3))
            for i in range(len(gold)):
                opts = [o for o in range(4) if o != gold[i]]; W3[i] = wq[i, opts] + 0.5
            W3 /= W3.sum(1, keepdims=True)
            obs = sup(codes, E, ti.invalid)
            states = [tuple("C" if E[i, j] == 0 else "W" for j in range(k)) for i in range(len(gold))]
            uni = np.array([exact_uniform_supp(s) for s in states])
            m_sup = (E == 0).sum(1)
            emp = []; perm = []
            for _ in range(DRAWS):
                c = codes.copy(); wr = E != 0
                u = rng.random(c.shape); cum = np.cumsum(W3, 1)
                idx = (u[:, :, None] > cum[:, None, :]).sum(2).clip(0, 2)                       # index among wrong options
                opt = np.array([[ [o for o in range(4) if o != gold[i]][idx[i, j]] for j in range(k)] for i in range(len(gold))])
                c[wr] = opt[wr]; emp.append(sup(c, E, ti.invalid))
                c2 = codes.copy()
                for i in range(len(gold)):
                    mm = np.flatnonzero(wr[i])
                    if len(mm) > 1: c2[i, mm] = c2[i, rng.permutation(mm)]
                perm.append(sup(c2, E, ti.invalid))
            emp = np.mean(emp, 0); perm = np.mean(perm, 0); rt = random_tie_supp(codes, E, gold)
            for key, v in (("obs", obs), ("uniform_exact", uni), ("empirical", emp), ("permuted", perm), ("random_tie", rt)): agg[key].append(100 * v.mean())
            for key, v in (("obs", obs), ("uniform_exact", uni), ("empirical", emp)):
                for mm_ in (1, 2, 3):
                    sel = (m_sup == mm_) if mm_ < 3 else (m_sup >= 3)
                    if sel.sum() >= 20: bym[key][mm_].append((float(v[sel].sum()), int(sel.sum())))
        res[f"{name}|k{k}"] = {"n_scenarios": len(agg["obs"]), **{f"suppression_pct_{key}": float(np.mean(v)) for key, v in agg.items()},
                               "by_correct_supporters_pct": {key: {str(m_): (100 * sum(a for a, _ in v) / sum(n for _, n in v) if v else None) for m_, v in d.items()} for key, d in bym.items()}}
        print(name, k, {a: round(b_, 2) for a, b_ in res[f"{name}|k{k}"].items() if a.startswith("suppression")}, flush=True)
json.dump(res, open(HERE / "e83_collision_mechanism.json", "w"), indent=1)
