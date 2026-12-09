"""E36: published-method-style baselines vs plurality and R3p on pooled development data (leave-languages-out, CPU). Specs were readable only as abstracts, so these are STAND-INS:
 dfpe_style: subject/language-adaptive exponential weights exp(gamma * group accuracy) with a competence quantile filter (abstract: DBSCAN fingerprint diversity step degenerates with 3 members and answer-letter outputs);
 prob_avg (R2), conf_max, conf_sum, and R3p. CAAF (trained seq2seq fusion on generated text) and OW/ISP (second-order statistics) cannot be faithfully reproduced from the abstracts and are NOT evaluated.
python experiments/e36_baselines.py [include|blend]"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31, e32_rc as E32, e23_reanalysis as e23  # noqa: E402
from kpes.aggregate import Plurality, correct_of  # noqa: E402
from kpes.retention import ProbAverage, ProbStacker, _group_acc, _softmax  # noqa: E402
S = E31.S; ROOT = E31.ROOT; sub = E31.sub

def votes(b, w):
    V = np.zeros((b.n, 4))
    for j, m in enumerate(S): V[np.arange(b.n), b.codes[:, m]] += w[:, j]
    return V

def run(kind):
    df, L = E31.load_all() if kind == "include" else E32.load_blend(); b = e23.make(df, L, "language", "gold", "cluster")
    langs = np.array(sorted(df.language.unique())); of = np.array([dict(zip(langs[np.random.default_rng(31).permutation(len(langs))], range(len(langs))))[l] % 5 for l in df.language]); res = {}
    for k in range(5):
        tr, te = np.flatnonzero(of != k), np.flatnonzero(of == k); c, e = sub(b, tr), sub(b, te); acc = 1 - c.E.mean(0)
        pl = Plurality().fit(c, S); okp = correct_of(e, pl.predict(e), S, acc)
        out = {"R3p": correct_of(e, ProbStacker().fit(c, S).predict(e), S, acc), "prob_avg": correct_of(e, ProbAverage().fit(c, S).predict(e), S, acc)}
        tab = _group_acc(c, S); Pm = _softmax(e.L)[:, S, :]
        # gamma by inner language CV on training languages (grid), subject-adaptive weights
        best = None
        for gam in (2.0, 5.0, 10.0, 20.0):
            for q in (0.0, 0.25):
                sc = 0
                il = np.array(sorted(set(df.language.iloc[tr]))); ip = np.random.default_rng(7).permutation(len(il))
                for j in range(3):
                    ho = np.isin(df.language.iloc[tr].to_numpy(), il[ip][j::3]); ci_, hi = tr[~ho], tr[ho]
                    cc, hh = sub(b, ci_), sub(b, hi); tb = _group_acc(cc, S); ta = tb[hh.g]
                    w = np.exp(gam * ta); w = np.where(ta >= np.quantile(ta, q, axis=1, keepdims=True) if q > 0 else True, w, 0)
                    sc += correct_of(hh, votes(hh, w).argmax(1), S, 1 - cc.E.mean(0)).sum()
                if best is None or sc > best[0]: best = (sc, gam, q)
        _, gam, q = best; ta = tab[e.g]; w = np.exp(gam * ta); w = np.where(ta >= np.quantile(ta, q, axis=1, keepdims=True) if q > 0 else True, w, 0)
        out["dfpe_style"] = correct_of(e, votes(e, w).argmax(1), S, acc)
        out["conf_max"] = correct_of(e, e.codes[np.arange(e.n), np.array(S)[Pm.max(2).argmax(1)]], S, acc)
        out["conf_sum"] = correct_of(e, Pm.sum(1).argmax(1), S, acc)
        for nme, o in out.items(): res.setdefault(nme, []).append(float(o.mean() - okp.mean()))
    o = {"kind": kind, "micro_gain_over_plurality_pp_mean_over_5_folds": {k: round(100 * float(np.mean(v)), 2) for k, v in res.items()}, "per_fold_pp": {k: [round(100 * x, 2) for x in v] for k, v in res.items()}}
    (ROOT / f"experiments/e36_baselines_{kind}.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o["micro_gain_over_plurality_pp_mean_over_5_folds"]))

if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "include")
