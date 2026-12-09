"""E37 confirmation sample: INCLUDE-base-44, 9 languages unused by E24/E29/E30, up to 400 items each, cluster=(language,subject).
Clusters assigned by greedy deficit balancing to fit 25% / cal 25% / test 50% (per language), seed 20261214; split in {dev,test}, part in {fit,cal,test}."""
import glob, numpy as np, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LANGS = ["North Macedonian", "Belarusian", "French", "Georgian", "Japanese", "Lithuanian", "Urdu", "Estonian", "German"]
rng = np.random.default_rng(20261214); out = []; T = {"fit": 0.25, "cal": 0.25, "test": 0.50}
for L in LANGS:
    d = pd.read_parquet(glob.glob(str(ROOT / "data/raw/include_base_44" / L / "test-*.parquet"))[0]).reset_index(drop=True)
    d["item_id"] = [f"{L}_{i}" for i in range(len(d))]; d["cluster"] = L + "|" + d.subject.astype(str)
    d = d.iloc[rng.permutation(len(d))].iloc[:400].reset_index(drop=True)
    sizes = d.cluster.value_counts(); cl = list(sizes.index); rng.shuffle(cl); cl.sort(key=lambda c: -sizes[c]); have = {k: 0 for k in T}; part = {}
    for c in cl:
        k = max(T, key=lambda k: T[k] * len(d) - have[k]); part[c] = k; have[k] += sizes[c]
    d["part"] = d.cluster.map(part); d["split"] = np.where(d.part == "test", "test", "dev"); out.append(d)
s = pd.concat(out).reset_index(drop=True); s.to_parquet(ROOT / "experiments/blend/e37_sample.parquet")
print(len(s), s.part.value_counts().to_dict(), s.groupby("language").part.value_counts().unstack().fillna(0).astype(int).to_dict("index"))
