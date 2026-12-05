"""Does logits_to_keep=1 change the letter logits versus full logits? 64 Qwen3-1.7B presentations (the 64 shortest-key sort slice of the saved set), batch 8, same order.
Compares (a) full-logits recompute vs (b) logits_to_keep=1 recompute vs (c) the saved E14 logits. Local GPU, 128 forward passes, no protocol quantity touched."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from e14_presentations import ROOT, load_rows, render
from e14_score import chat
from e12_blend_score import cached_revision

mid = "Qwen/Qwen3-1.7B"; rev = cached_revision(mid)
saved = json.load(open(ROOT / "data/raw/blend/e14/Qwen3-1.7B/presentations.json"))
sample = pd.read_csv(ROOT / "experiments/blend/e14_sample.csv"); rows = load_rows(sample.mcqid)
tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"
model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
ids = [tok.encode(L, add_special_tokens=False)[0] for L in "ABCD"]
texts = {}
for q in sample.mcqid:
    for r in range(4):
        for f in range(3):
            s, u, _ = render(rows.loc[q], r, f); texts[f"{q}|{r}|{f}"] = chat(tok, s, u)
order = sorted(texts, key=lambda k: len(texts[k]))[:64]
full, keep = [], []
with torch.no_grad():
    for s in range(0, 64, 8):
        ch = order[s:s + 8]; enc = tok([texts[k] for k in ch], return_tensors="pt", padding=True).to("cuda")
        full.append(model(**enc).logits[:, -1, ids].float().cpu().numpy())
        keep.append(model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy())
full, keep = np.concatenate(full), np.concatenate(keep); sv = np.array([saved[k] for k in order])
res = {"n": 64, "max_abs_full_vs_keep": float(np.abs(full - keep).max()), "max_abs_saved_vs_keep": float(np.abs(sv - keep).max()),
       "max_abs_saved_vs_full": float(np.abs(sv - full).max()), "argmax_agree_full_keep": float((full.argmax(1) == keep.argmax(1)).mean()),
       "argmax_agree_saved_full": float((sv.argmax(1) == full.argmax(1)).mean())}
print(res); (ROOT / "experiments/e14_logits_keep_check.json").write_text(json.dumps(res, indent=1))
