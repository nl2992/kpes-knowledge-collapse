"""Freeze the second-anchor cascade (E56) from DEV data only. Anchor 2 = Mistral-7B-Instruct-v0.3 (bnb-4bit); members and their temperatures unchanged from the
E47 frozen config. Anchor temperature by NLL grid (0.25-8.0) on the 8,900 dev items; tau = median anchor calibrated max-prob on dev. Writes experiments/e56_frozen_config.json."""
import json, sys, hashlib
from pathlib import Path
import numpy as np
import pyarrow.parquet  # noqa: F401
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31
ROOT = E31.ROOT; df, L3 = E31.load_all(); R = json.load(open(ROOT / "experiments/results/e56/dev.json")); old = json.load(open(ROOT / "experiments/e47_frozen_config.json"))
A = np.array([R[i] for i in df.item_id]); L = np.concatenate([L3, A[:, None, :]], 1); y = df.gold.to_numpy().astype(int)
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
Ta = float(min(np.arange(0.25, 8.01, 0.25), key=lambda t: -lsm(A / t)[np.arange(len(y)), y].mean())); T = old["temperatures_dev_fit"][:3] + [Ta]
conf = np.exp(lsm(A / Ta)).max(1); tau = float(np.quantile(conf, 0.5)); pool = sum(lsm(L[:, m] / T[m]) for m in range(4)); pred = np.where(conf < tau, pool.argmax(1), A.argmax(1))
cfg = {"anchor": "unsloth/mistral-7b-instruct-v0.3-bnb-4bit", "members": old["members"], "model_order": ["Qwen2.5-3B", "Phi-4-mini", "SmolLM3-3B", "Mistral-7B"], "temperatures_dev_fit": T, "tau_conf_quantile_0.5_of_dev": tau,
       "dev_n": len(y), "dev_anchor_acc_pct": 100 * float((A.argmax(1) == y).mean()), "dev_full_pool_acc_pct": 100 * float((pool.argmax(1) == y).mean()), "dev_pooled_acc_of_frozen_cascade_in_sample_pct": 100 * float((pred == y).mean()), "dev_query_rate_at_tau": float((conf < tau).mean()),
       "dev_scores_sha256": hashlib.sha256(Path(ROOT / "experiments/results/e56/dev.json").read_bytes()).hexdigest(),
       "rule": "query small members iff anchor calibrated max-prob < tau; else anchor argmax; if queried, argmax of sum over 4 models of log_softmax(logits/T_m)"}
(ROOT / "experiments/e56_frozen_config.json").write_text(json.dumps(cfg, indent=1)); print(json.dumps(cfg, indent=1))
