"""E57: score a THIRD-FAMILY ANCHOR (Gemma-2-9B-it, unsloth bnb-4bit) on a split: dev (8,900 INCLUDE dev items), e48 (10,624 frozen confirmation items) or e49 (4,920 Global-MMLU-Lite items).
Same E24 prompt / letter logits / token-budget batching as E48. Resumable; output experiments/results/e57/<split>.json {item_id: [logit_A..D]}. Local GPU only.
python experiments/e57_score.py --split dev|e48|e49"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
MID = "unsloth/gemma-2-9b-it-bnb-4bit"; OUT = ROOT / "experiments/results/e57"; CAP = 11000


def main():
    import pyarrow.parquet  # noqa: F401  (must load before torch on this machine: access violation otherwise)
    import argparse; ap = argparse.ArgumentParser(); ap.add_argument("--split", required=True, choices=["dev", "e48", "e49"]); a = ap.parse_args()
    if a.split == "dev":
        import e31_diagnose as e31
        df, _ = e31.load_all()
    elif a.split == "e48":
        import e48_score; df = e48_score.build_df()
    else:
        import e49_score; df = e49_score.build_df()
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from e24_score import prompt
    from e12_blend_score import cached_revision
    assert len(df) <= CAP and df.item_id.is_unique
    OUT.mkdir(parents=True, exist_ok=True); f = OUT / f"{a.split}.json"; res = json.loads(f.read_text()) if f.exists() else {}
    rev = cached_revision(MID); tok = AutoTokenizer.from_pretrained(MID, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MID, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    LET = [" A", " B", " C", " D"]; ids = [tok.encode(L, add_special_tokens=False) for L in LET]; assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 4; ids = [e[0] for e in ids]
    import re as _re
    from e24_score import SYS0
    from e12_blend_score import DATE
    def prompt_g(tok, row):   # Gemma-2's chat template rejects the system role: fold SYS0 into the user turn (model-specific, recorded in the protocol)
        user = str(row.question).strip() + "\n" + "\n".join(f"{L}. {row['option_' + L.lower()]}" for L in "ABCD")
        try:
            t = tok.apply_chat_template([{"role": "system", "content": SYS0}, {"role": "user", "content": user}], tokenize=False, add_generation_prompt=True)
        except Exception:
            t = tok.apply_chat_template([{"role": "user", "content": SYS0 + "\n\n" + user}], tokenize=False, add_generation_prompt=True)
        if tok.bos_token and t.startswith(tok.bos_token): t = t[len(tok.bos_token):]   # the tokenizer adds BOS itself at encode time; avoid a double BOS
        return t + "Answer:"
    texts = {r.item_id: prompt_g(tok, r) for _, r in df.iterrows()}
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
    assert len(res) == len(df); f.write_text(json.dumps(res)); (OUT / f"{a.split}.meta.json").write_text(json.dumps({"model": MID, "revision": rev, "n": len(res), "token_check_mismatch": bad})); print("done", len(res))


if __name__ == "__main__":
    main()
