"""Score the E14 presentations (640 items x 12 presentations) for one or more models. Local GPU only.

python experiments/e14_score.py [--models ...]   (needs torch; run with the GPU env, HF_HUB_OFFLINE=1)
Output: data/raw/blend/e14/<model>/presentations.json  {"mcqid|r|f": [logit_A..logit_D]} (letters as displayed)
plus .meta.json (revision, letter ids, contextual token check, prompt samples, item hash).
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

from e14_presentations import ROOT, load_rows, render  # noqa: E402
from e12_blend_score import DATE, MODELS, cached_revision  # noqa: E402

import os
VARIANT = os.environ.get("E14_VARIANT", "frozen")
assert VARIANT in ("frozen", "natural"), f"E14_VARIANT must be frozen or natural, got {VARIANT!r}"          # "natural": prefix ends "Answer:" and letters are the " A".." D" tokens (reports/e14_natural_protocol.md)
SAMPLE = os.environ.get("E14_SAMPLE", "e14_sample.csv")   # aggregator labels use agg_cal_sample.csv (output dir agg_cal)
P0ONLY = os.environ.get("E14_P0_ONLY") == "1"   # E23: one presentation (r=0, f=0) per item
OUT = ROOT / "data" / "raw" / "blend" / (("e14" if VARIANT == "frozen" else "e14_natural") if SAMPLE == "e14_sample.csv" else ("e23_" + VARIANT if SAMPLE == "manifest.csv" else "agg_cal"))
POOL = ["Qwen/Qwen2.5-1.5B-Instruct", "Qwen/Qwen2.5-3B-Instruct", "Qwen/Qwen3-1.7B", "microsoft/Phi-4-mini-instruct", "HuggingFaceTB/SmolLM3-3B"]
assert all(m in MODELS for m in POOL)


def chat(tok, system, user):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": user}]
    try:
        t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except Exception:
        t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    return re.sub(r"Today Date: \d{2} \w+ \d{4}", f"Today Date: {DATE}", t) + ("Answer: " if VARIANT == "frozen" else "Answer:")


def score(mid, sample, rows, batch=8):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    rev = cached_revision(mid)
    tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    LET = "ABCD" if VARIANT == "frozen" else [" A", " B", " C", " D"]
    ids = [tok.encode(L, add_special_tokens=False) for L in LET]
    assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 4, (mid, ids)
    ids = [e[0] for e in ids]
    texts = {}
    for q in sample.mcqid:
        for r in range(1 if P0ONLY else 4):
            for f in range(1 if P0ONLY else 3):
                s, u, _ = render(rows.loc[q], r, f)
                texts[f"{q}|{r}|{f}"] = chat(tok, s, u)
    # contextual check: prompt + letter must tokenise as the prompt's tokens followed by exactly the letter id
    # DEVIATION D1 (reports/protocol_deviations.md): the frozen "Answer: " prefix merges " A" on joint tokenisation, so the
    # check is recorded (count of mismatching presentation x letter pairs) instead of asserted. Scoring itself is unchanged.
    n_mismatch = n_checked = 0
    for key in texts:
        base = tok(texts[key], add_special_tokens=False).input_ids
        for L, i in zip(LET, ids):
            full = tok(texts[key] + L, add_special_tokens=False).input_ids
            n_checked += 1; n_mismatch += int(full != base + [i])
    if VARIANT != "frozen":
        assert n_mismatch == 0, f"natural variant must pass the contextual token check: {mid} {n_mismatch}/{n_checked}"
    order = sorted(texts, key=lambda k: len(texts[k]))
    res = {}
    with torch.no_grad():
        for s in range(0, len(order), batch):
            chunk = order[s:s + batch]
            enc = tok([texts[k] for k in chunk], return_tensors="pt", padding=True).to("cuda")
            lg = model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy()
            for k, v in zip(chunk, lg):
                res[k] = v.tolist()
    assert len(res) == len(texts) == len(sample) * (1 if P0ONLY else 12)
    dest = OUT / mid.split("/")[-1]
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "presentations.json").write_text(json.dumps(res))
    (dest / "presentations.meta.json").write_text(json.dumps({
        "model": mid, "revision": rev, "letter_token_ids": ids, "contextual_token_check": {"checked": n_checked, "mismatch": n_mismatch, "deviation": ("D1" if VARIANT == "frozen" else None), "variant": VARIANT}, "dtype": "bfloat16",
        "n": len(res), "keys_sha256": hashlib.sha256("\n".join(sorted(res)).encode()).hexdigest(),
        "prompt_samples": {f: texts[f"{sample.mcqid[0]}|0|{f}"] for f in range(1 if P0ONLY else 3)}}, indent=1))
    del model
    torch.cuda.empty_cache()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--models", nargs="+", default=POOL)
    a = ap.parse_args()
    sample = pd.read_csv(ROOT / "experiments" / "blend" / SAMPLE)
    rows = load_rows(sample.mcqid)
    for mid in a.models:
        if (OUT / mid.split("/")[-1] / "presentations.json").exists():
            print("cached", mid); continue
        score(mid, sample, rows); print("done", mid, flush=True)
