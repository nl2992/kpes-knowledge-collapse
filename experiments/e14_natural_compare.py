"""Variant comparison for E14-S: prediction changes, singleton overlap, per-model accuracy (frozen vs natural scoring). CPU; run after both variants are scored."""
import json, os, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e14_analysis as A

def load(v):
    os.environ["E14_VARIANT"] = v
    A.VARIANT = v; A.E14DIR = "e14" if v == "frozen" else "e14_natural"
    return A.load(False)
s, tag, gold, Pf = load("frozen"); _, _, _, Pn = load("natural")
n = len(s); out = {"prediction_change_rate": float((Pf != Pn).mean())}
out["per_model"] = {m: {"acc_frozen": float((Pf[i] == gold[:, None, None]).mean()), "acc_natural": float((Pn[i] == gold[:, None, None]).mean()),
                        "change_rate": float((Pf[i] != Pn[i]).mean())} for i, m in enumerate(A.POOL)}
for name, mem in A.ENS.items():
    idx = [A.POOL.index(m) for m in mem]; res = {}
    for lab, P in (("frozen", Pf), ("natural", Pn)):
        stab = (P == gold[None, :, None, None]).reshape(len(A.POOL), n, 12).mean(-1)
        hi, lo = stab[idx] >= 10 / 12, stab[idx] <= 4 / 12
        res[lab] = (hi.sum(0) == 1) & ((hi | lo).sum(0) == len(idx))
    out[name] = {"singletons_frozen": int(res["frozen"].sum()), "singletons_natural": int(res["natural"].sum()),
                 "overlap": int((res["frozen"] & res["natural"]).sum()), "gained": int((~res["frozen"] & res["natural"]).sum()), "lost": int((res["frozen"] & ~res["natural"]).sum()),
                 "gate_ge20_natural": bool(res["natural"].sum() >= 20)}
print(json.dumps(out, indent=1)); (Path(__file__).resolve().parent / "e14_natural_compare.json").write_text(json.dumps(out, indent=1))
