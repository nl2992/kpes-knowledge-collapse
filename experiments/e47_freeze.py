"""Freeze the anchor-cascade method (reads DEV data only, E24+E29+E30 pooled; never touches confirmation items). Writes experiments/e47_frozen_config.json."""
import hashlib, json, sys, glob, os
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.parquet  # noqa: F401
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31
ROOT = E31.ROOT; df, L3 = E31.load_all(); R = json.load(open(ROOT / "experiments/results/e45/llama.json"))
L = np.concatenate([L3, np.array([R[i] for i in df.item_id])[:, None, :]], 1); y = df.gold.to_numpy().astype(int)
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
T = [float(min(np.arange(0.25, 8.01, 0.25), key=lambda t: -lsm(L[:, m] / t)[np.arange(len(y)), y].mean())) for m in range(4)]
conf = np.exp(lsm(L[:, 3] / T[3])).max(1); tau = float(np.quantile(conf, 0.5))
pool = sum(lsm(L[:, m] / T[m]) for m in range(4)); pred = np.where(conf < tau, pool.argmax(1), L[:, 3].argmax(1))
used = pd.concat([pd.read_parquet(ROOT / f"experiments/blend/{n}_sample.parquet") for n in ("include", "e29", "e30", "e37")]); ids = set(used.item_id)
conf_items = []
for f in sorted(glob.glob(str(ROOT / "data/raw/include_base_44/*/test-*.parquet"))):
    lang = os.path.basename(os.path.dirname(f)); n = len(pd.read_parquet(f)); conf_items += [f"{lang}_{i}" for i in range(n) if f"{lang}_{i}" not in ids]
cfg = {"anchor": "unsloth/Llama-3.1-8B-Instruct-bnb-4bit", "members": ["Qwen/Qwen2.5-3B-Instruct", "microsoft/Phi-4-mini-instruct", "HuggingFaceTB/SmolLM3-3B"], "model_order": ["Qwen2.5-3B", "Phi-4-mini", "SmolLM3-3B", "Llama-3.1-8B"],
       "temperatures_dev_fit": T, "tau_conf_quantile_0.5_of_dev": tau, "dev_n": len(y), "dev_pooled_acc_of_frozen_cascade_in_sample_pct": 100 * float((pred == y).mean()),
       "dev_query_rate_at_tau": float((conf < tau).mean()), "confirmation_item_ids_n": len(conf_items), "confirmation_item_ids_sha256": hashlib.sha256("\n".join(conf_items).encode()).hexdigest(),
       "rule": "query small members iff anchor calibrated max-prob < tau; else anchor argmax; if queried, argmax of sum over 4 models of log_softmax(logits/T_m)"}
(ROOT / "experiments/e47_frozen_config.json").write_text(json.dumps(cfg, indent=1)); (ROOT / "experiments/e47_confirmation_item_ids.txt").write_text("\n".join(conf_items)); print(json.dumps(cfg, indent=1))
