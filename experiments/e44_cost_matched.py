"""E44 (dev, CPU): same-cost (3 member passes) comparison with paired cluster bootstrap, pooled over the E36 leave-languages-out folds.
Methods: plurality, best single member (chosen on training folds), calibrated prob average, R3p (KPES-R). Writes experiments/e44_cost_matched.json."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31, e23_reanalysis as e23  # noqa: E402
from kpes.aggregate import Plurality, correct_of  # noqa: E402
from kpes.retention import ProbAverage, ProbStacker  # noqa: E402
S = E31.S; sub = E31.sub; ROOT = E31.ROOT
df, L = E31.load_all(); b = e23.make(df, L, "language", "gold", "cluster")
langs = np.array(sorted(df.language.unique())); mp = dict(zip(langs[np.random.default_rng(31).permutation(len(langs))], range(len(langs)))); of = np.array([mp[l] % 5 for l in df.language])
ok = {k: np.zeros(b.n) for k in ("plurality", "best_single", "prob_avg", "R3p")}
for k in range(5):
    tr, te = np.flatnonzero(of != k), np.flatnonzero(of == k); c, e = sub(b, tr), sub(b, te); acc = 1 - c.E.mean(0)
    ok["plurality"][te] = correct_of(e, Plurality().fit(c, S).predict(e), S, acc)
    ok["prob_avg"][te] = correct_of(e, ProbAverage().fit(c, S).predict(e), S, acc)
    ok["R3p"][te] = correct_of(e, ProbStacker().fit(c, S).predict(e), S, acc)
    j = int(np.argmax(acc[S])); ok["best_single"][te] = 1 - e.E[:, S[j]]
cl = df.cluster.values; u = np.unique(cl); ix = {g: np.flatnonzero(cl == g) for g in u}; rng = np.random.default_rng(44)
def ci(x):
    r = []
    for _ in range(2000):
        s = np.concatenate([ix[g] for g in rng.choice(u, len(u))]); r.append(x[s].mean())
    return [100 * float(np.percentile(r, 2.5)), 100 * float(np.percentile(r, 97.5))]
out = {"n": int(b.n), "acc_pct": {k: 100 * float(v.mean()) for k, v in ok.items()}, "contrasts_pp": {}}
for a, c2 in (("R3p", "plurality"), ("R3p", "prob_avg"), ("R3p", "best_single"), ("prob_avg", "plurality"), ("prob_avg", "best_single"), ("plurality", "best_single")):
    d = ok[a] - ok[c2]; out["contrasts_pp"][f"{a} - {c2}"] = {"mean": 100 * float(d.mean()), "ci95": ci(d)}
(ROOT / "experiments/e44_cost_matched.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
