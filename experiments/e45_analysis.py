"""E45 analysis (dev, CPU): is the E39 Llama-8B gain just a stronger model? Full-population same-folds comparison (E36/E44 folds).
Methods: 3-member plurality / prob avg / R3p; Llama alone; 4-member (3 + Llama) prob avg / plurality / R3p. Paired cluster bootstrap. Writes experiments/e45_analysis.json."""
import json, sys
from pathlib import Path
import numpy as np
import pyarrow.parquet  # noqa: F401  (load before torch-dependent imports)
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31, e23_reanalysis as e23  # noqa: E402
from kpes.aggregate import Plurality, correct_of  # noqa: E402
from kpes.retention import ProbAverage, ProbStacker  # noqa: E402
ROOT = E31.ROOT; sub = E31.sub
df, L3 = E31.load_all(); R = json.load(open(ROOT / "experiments/results/e45/llama.json")); assert all(i in R for i in df.item_id)
L4 = np.concatenate([L3, np.array([R[i] for i in df.item_id])[:, None, :]], 1)
e23.POOL = E31.M3 + ["Llama-3.1-8B-Instruct"]
b = e23.make(df, L4, "language", "gold", "cluster"); S3, S4 = [0, 1, 2], [0, 1, 2, 3]
langs = np.array(sorted(df.language.unique())); mp = dict(zip(langs[np.random.default_rng(31).permutation(len(langs))], range(len(langs)))); of = np.array([mp[l] % 5 for l in df.language])
names = ["plurality3", "prob_avg3", "R3p_3", "llama_alone", "plurality4", "prob_avg4", "R3p_4"]; ok = {k: np.zeros(b.n) for k in names}
for k in range(5):
    tr, te = np.flatnonzero(of != k), np.flatnonzero(of == k); c, e = sub(b, tr), sub(b, te); acc = 1 - c.E.mean(0)
    ok["plurality3"][te] = correct_of(e, Plurality().fit(c, S3).predict(e), S3, acc); ok["prob_avg3"][te] = correct_of(e, ProbAverage().fit(c, S3).predict(e), S3, acc)
    ok["R3p_3"][te] = correct_of(e, ProbStacker().fit(c, S3).predict(e), S3, acc); ok["llama_alone"][te] = 1 - e.E[:, 3]
    ok["plurality4"][te] = correct_of(e, Plurality().fit(c, S4).predict(e), S4, acc); ok["prob_avg4"][te] = correct_of(e, ProbAverage().fit(c, S4).predict(e), S4, acc)
    ok["R3p_4"][te] = correct_of(e, ProbStacker().fit(c, S4).predict(e), S4, acc)
cl = df.cluster.values; u = np.unique(cl); ix = {g: np.flatnonzero(cl == g) for g in u}; rng = np.random.default_rng(45)
def ci(x):
    r = [x[np.concatenate([ix[g] for g in rng.choice(u, len(u))])].mean() for _ in range(2000)]; return [100 * float(np.percentile(r, 2.5)), 100 * float(np.percentile(r, 97.5))]
out = {"n": int(b.n), "acc_pct": {k: 100 * float(v.mean()) for k, v in ok.items()}, "contrasts_pp": {}}
for a, c2 in (("llama_alone", "R3p_3"), ("llama_alone", "plurality3"), ("llama_alone", "prob_avg3"), ("prob_avg4", "plurality3"), ("prob_avg4", "prob_avg3"), ("prob_avg4", "llama_alone"), ("R3p_4", "prob_avg4"), ("R3p_4", "llama_alone"), ("R3p_4", "R3p_3"), ("R3p_3", "plurality3")):
    d = ok[a] - ok[c2]; out["contrasts_pp"][f"{a} - {c2}"] = {"mean": 100 * float(d.mean()), "ci95": ci(d)}
(ROOT / "experiments/e45_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
