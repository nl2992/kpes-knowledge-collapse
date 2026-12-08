"""E30 second prospective mixed-family sample: INCLUDE-base-44, 10 languages disjoint from E24, 250 items each, cluster=(language,subject), 25% dev / 75% test by cluster, seed 20261213."""
import glob, numpy as np, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LANGS = ["Albanian", "Armenian", "Azerbaijani", "Bulgarian", "Croatian", "Finnish", "Hungarian", "Malayalam", "Serbian", "Uzbek", "Tagalog", "Malay"]
rng = np.random.default_rng(20261213); out = []
for L in LANGS:
    d = pd.read_parquet(glob.glob(str(ROOT / "data/raw/include_base_44" / L / "test-*.parquet"))[0]).reset_index(drop=True)
    d["item_id"] = [f"{L}_{i}" for i in range(len(d))]; d["cluster"] = L + "|" + d.subject.astype(str)
    d = d.iloc[rng.permutation(len(d))].iloc[:400]
    cl = sorted(d.cluster.unique()); rng.shuffle(cl); target = 0.25 * len(d); dev, n = set(), 0
    for c in cl:
        if n >= target: break
        dev.add(c); n += (d.cluster == c).sum()
    d["split"] = np.where(d.cluster.isin(dev), "dev", "test"); out.append(d)
s = pd.concat(out).reset_index(drop=True); s.to_parquet(ROOT / "experiments/blend/e30_sample.parquet")
print(len(s), s.split.value_counts().to_dict(), s.groupby("split").cluster.nunique().to_dict())
