"""E24 sample draw (reports/e24_protocol.md). CohereLabs/include-base-44 (Apache-2.0), 8 prespecified languages, 200 items each,
cluster = (language, subject); clusters assigned to dev (25%) or test (75%) before any scoring. seed 20261210."""
import glob, numpy as np, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LANGS = ["Arabic", "Chinese", "Hindi", "Korean", "Russian", "Spanish", "Turkish", "Vietnamese"]
rng = np.random.default_rng(20261210); out = []
for L in LANGS:
    d = pd.read_parquet(glob.glob(str(ROOT / "data/raw/include_base_44" / L / "test-*.parquet"))[0]).reset_index(drop=True)
    d["item_id"] = [f"{L}_{i}" for i in range(len(d))]; d["cluster"] = L + "|" + d.subject.astype(str)
    d = d.iloc[rng.permutation(len(d))].iloc[:200]
    cl = sorted(d.cluster.unique()); rng.shuffle(cl); target = 0.25 * len(d); dev, n = set(), 0
    for c in cl:
        if n >= target: break
        dev.add(c); n += (d.cluster == c).sum()
    d["split"] = np.where(d.cluster.isin(dev), "dev", "test"); out.append(d)
s = pd.concat(out).reset_index(drop=True)
s.to_parquet(ROOT / "experiments/blend/include_sample.parquet")
print(len(s), s.groupby("language").split.value_counts().unstack().to_dict("index"), s.answer.astype(str).value_counts().to_dict())
