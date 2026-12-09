"""E24: score the INCLUDE sample (reports/e24_protocol.md). One presentation per item, E14-S convention (prefix "Answer:", letters " A".." D", contextual check asserted).
python experiments/e24_score.py [--split dev|test|all] [--models ...]   cap 8,000 forward passes; output data/raw/include/<model>/<split>.json {item_id: [logit_A..D]}
"""
import argparse, hashlib, json, re, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e12_blend_score import DATE, cached_revision  # noqa: E402
from e14_presentations import ROOT, SYS0  # noqa: E402

POOL = ["ibm-granite/granite-3.3-2b-instruct", "tiiuae/Falcon3-3B-Instruct", "HuggingFaceTB/SmolLM2-1.7B-Instruct", "Qwen/Qwen2.5-3B-Instruct", "microsoft/Phi-4-mini-instruct", "HuggingFaceTB/SmolLM3-3B"]
OUT = ROOT / "data" / "raw" / "include_e37"


def prompt(tok, row):
    user = str(row.question).strip() + "\n" + "\n".join(f"{L}. {row['option_' + L.lower()]}" for L in "ABCD")
    msgs = [{"role": "system", "content": SYS0}, {"role": "user", "content": user}]
    try:
        t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except Exception:
        t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    return re.sub(r"Today Date: \d{2} \w+ \d{4}", f"Today Date: {DATE}", t) + "Answer:"


import os
BATCH = int(os.environ.get('E37_BATCH', '8'))  # speed/memory setting only; recorded in meta


def score(mid, df, split, batch=BATCH):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    rev = cached_revision(mid)
    tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"
    tok.pad_token = tok.pad_token or tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    LET = [" A", " B", " C", " D"]; ids = [tok.encode(L, add_special_tokens=False) for L in LET]
    assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 4; ids = [e[0] for e in ids]
    texts = {r.item_id: prompt(tok, r) for _, r in df.iterrows()}
    bad = 0
    for k, t in texts.items():
        base = tok(t, add_special_tokens=False).input_ids
        for L, i in zip(LET, ids):
            bad += int(tok(t + L, add_special_tokens=False).input_ids != base + [i])
    assert bad == 0, f"contextual token check failed {mid}: {bad}"
    order = sorted(texts, key=lambda k: len(texts[k])); res = {}
    with torch.no_grad():
        for s in range(0, len(order), batch):
            ch = order[s:s + batch]
            enc = tok([texts[k] for k in ch], return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
            lg = model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy()
            for k, v in zip(ch, lg): res[k] = v.tolist()
    assert len(res) == len(df)
    d = OUT / mid.split("/")[-1]; d.mkdir(parents=True, exist_ok=True)
    (d / f"{split}.json").write_text(json.dumps(res))
    (d / f"{split}.meta.json").write_text(json.dumps({"model": mid, "revision": rev, "n": len(res), "token_check_mismatch": bad, "keys_sha256": hashlib.sha256("\n".join(sorted(res)).encode()).hexdigest(), "sample": texts[order[0]]}, indent=1))
    del model; torch.cuda.empty_cache()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--split", default="dev"); ap.add_argument("--models", nargs="+", default=POOL); a = ap.parse_args()
    s = pd.read_parquet(ROOT / "experiments/blend/e37_sample.parquet")
    df = s if a.split == "all" else s[s.split == a.split]
    assert len(df) * len(a.models) <= 21000
    for m in a.models:
        if (OUT / m.split("/")[-1] / f"{a.split}.json").exists(): print("cached", m); continue
        score(m, df, a.split); print("done", m, flush=True)
