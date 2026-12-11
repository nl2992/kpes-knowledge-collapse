"""E55 replication sample (reports/upgrade_v3/e55_reliability_protocol.md): 81 BLEnD MCQ test items per country (1,296), none in the E14 sample, seed 20261211.
Writes experiments/blend/e55_sample.csv."""
import hashlib
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
man = pd.read_csv(ROOT / "experiments/blend/manifest.csv"); man = man[man.split == "test"]
e14 = set(pd.read_csv(ROOT / "experiments/blend/e14_sample.csv").item_id); rest = man[~man.item_id.isin(e14)]
rng = np.random.default_rng(20261211); keep = []
for c in sorted(rest.country.unique()):
    d = rest[rest.country == c].sort_values("mcqid"); assert len(d) >= 81, (c, len(d)); keep.append(d.iloc[rng.permutation(len(d))[:81]])
s = pd.concat(keep).sort_values(["country", "mcqid"]).reset_index(drop=True)
assert len(s) == 1296 and s.mcqid.is_unique and not set(s.item_id) & e14
s.to_csv(ROOT / "experiments/blend/e55_sample.csv", index=False)
print(len(s), s.template.nunique(), "templates;", "sha256", hashlib.sha256("\n".join(s.mcqid).encode()).hexdigest())
