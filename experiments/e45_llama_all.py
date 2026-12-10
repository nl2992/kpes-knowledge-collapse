"""E45: score Llama-3.1-8B (4-bit) as an ordinary ensemble member on all 8,900 INCLUDE dev items (E24 prompt, letter logits, same as members).
Resumable; cap 9,000 passes; output experiments/results/e45/llama.json {item_id: [logit_A..D]}. Local GPU only."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
MID = "unsloth/Llama-3.1-8B-Instruct-bnb-4bit"; OUT = ROOT / "experiments/results/e45"; CAP = 9000


def main():
    import pyarrow.parquet  # noqa: F401  (must load before torch on this machine: access violation otherwise)
    import e31_diagnose as e31
    df, _ = e31.load_all()
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from e24_score import prompt
    from e12_blend_score import cached_revision
    assert len(df) <= CAP and df.item_id.is_unique
    OUT.mkdir(parents=True, exist_ok=True); f = OUT / "llama.json"; res = json.loads(f.read_text()) if f.exists() else {}
    rev = cached_revision(MID); tok = AutoTokenizer.from_pretrained(MID, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MID, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    LET = [" A", " B", " C", " D"]; ids = [tok.encode(L, add_special_tokens=False) for L in LET]; assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 4; ids = [e[0] for e in ids]
    texts = {r.item_id: prompt(tok, r) for _, r in df.iterrows()}
    bad = sum(int(tok(t + L, add_special_tokens=False).input_ids != tok(t, add_special_tokens=False).input_ids + [i]) for t in list(texts.values())[:300] for L, i in zip(LET, ids)); assert bad == 0, f"contextual token mismatch {bad}"
    tl = {k: min(len(tok(t, add_special_tokens=False).input_ids), 2048) for k, t in texts.items()}   # token-length batching (char length misleads for non-Latin scripts)
    todo = sorted((k for k in texts if k not in res), key=lambda k: tl[k]); print("todo", len(todo), flush=True); n = 0
    with torch.no_grad():
        s = 0
        while s < len(todo):
            bs = 1
            while bs < 8 and s + bs < len(todo) and (bs + 1) * tl[todo[s + bs]] <= 3000: bs += 1
            ch = todo[s:s + bs]; s += bs
            enc = tok([texts[k] for k in ch], return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
            lg = model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy(); assert np.isfinite(lg).all()
            for k, v in zip(ch, lg): res[k] = v.tolist()
            n += 1
            if n % 25 == 0: f.write_text(json.dumps(res)); print(len(res), flush=True)
    assert len(res) == len(df); f.write_text(json.dumps(res)); (OUT / "llama.meta.json").write_text(json.dumps({"model": MID, "revision": rev, "n": len(res)})); print("done", len(res))


if __name__ == "__main__":
    main()
