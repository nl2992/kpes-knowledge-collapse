"""Calibration sample for the retention-aware aggregator labels (reports/retention_aggregator_protocol.md).
600 calibration items, country quotas 38 x 8 + 37 x 8 (countries in sorted order, first 8 get 38), at most 3 per template within a country, seed 20261208."""
import numpy as np
import pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
man = pd.read_csv(ROOT / "experiments/blend/manifest.csv"); man = man[man.split == "calibration"]
rng = np.random.default_rng(20261208)
keep = []
for i, c in enumerate(sorted(man.country.unique())):
    quota = 38 if i < 8 else 37
    d = man[man.country == c].sort_values("mcqid"); d = d.iloc[rng.permutation(len(d))]
    take, cnt = [], {}
    for j, r in d.iterrows():
        if cnt.get(r.template, 0) >= 3: continue
        cnt[r.template] = cnt.get(r.template, 0) + 1; take.append(j)
        if len(take) == quota: break
    assert len(take) == quota, (c, len(take))
    keep.append(d.loc[take])
s = pd.concat(keep).sort_values(["country", "mcqid"]).reset_index(drop=True)
assert len(s) == 600 and not (set(s.template) & set(pd.read_csv(ROOT / "experiments/blend/e14_sample.csv").template))
s.to_csv(ROOT / "experiments/blend/agg_cal_sample.csv", index=False)
print(len(s), s.country.nunique(), s.template.nunique())
