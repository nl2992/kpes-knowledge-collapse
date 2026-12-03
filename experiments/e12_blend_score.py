"""Score the BLEnD manifest items by next-token letter logit (protocol frozen in reports/blend_preregistration.md, section 4).

Usage (needs torch + CUDA; run outside the project env):
  python experiments/e12_blend_score.py --split calibration [--variant primary|alt] [--models id1 id2 ...]
Output: data/raw/blend/responses/<model>/<split>_<variant>.json  {mcqid: [logit_A, logit_B, logit_C, logit_D]}
        and a sidecar .meta.json (model id, revision, tokenizer, dtype, item count, sha256 of the item list).
Test items are only scored with --split test, after the analysis script is committed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BLEND = ROOT / "external" / "BLEnD" / "evaluation" / "mc_data" / "v1.1"
OUT = ROOT / "data" / "raw" / "blend" / "responses"
MODELS = ["Qwen/Qwen2.5-1.5B-Instruct", "Qwen/Qwen2.5-3B-Instruct", "Qwen/Qwen3-1.7B", "microsoft/Phi-4-mini-instruct",
          "HuggingFaceTB/SmolLM2-1.7B-Instruct", "allenai/OLMo-2-0425-1B-Instruct", "ibm-granite/granite-3.3-2b-instruct",
          "tiiuae/Falcon3-3B-Instruct", "HuggingFaceTB/SmolLM3-3B"]
DATE = "01 December 2026"   # fixed so templates that embed the current date (SmolLM3) render identically on every run
SYSTEM = "Answer the multiple-choice question about cultural knowledge with a single letter: A, B, C or D."


def load_items(split: str, variant: str) -> pd.DataFrame:
    man = pd.read_csv(ROOT / "experiments" / "blend" / "manifest.csv")
    man = man[man.split == split]
    col = "mcqid" if variant == "primary" else "mcqid_alt"
    ids = set(man[col].dropna())
    d = pd.concat([pd.read_csv(BLEND / f"mc_questions_file-{i}.csv") for i in (1, 2)], ignore_index=True)
    d = d[d.MCQID.isin(ids)].drop_duplicates("MCQID").set_index("MCQID")
    assert len(d) == len(ids), (len(d), len(ids))
    return d.loc[sorted(ids)]


def user_text(row) -> str:
    stem = row.prompt.split(" Without any explanation")[0].strip()
    opts = json.loads(row.choices)
    return stem + "\n" + "\n".join(f"{k}. {opts[k]}" for k in "ABCD")


def chat(tok, text: str) -> str:
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]
    try:
        t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except Exception:
        t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    t = re.sub(r"Today Date: \d{2} \w+ \d{4}", f"Today Date: {DATE}", t)   # SmolLM3 renders strftime_now(); fix it
    return t + "Answer: "


def cached_revision(mid: str) -> str:
    from huggingface_hub import constants
    root = Path(constants.HF_HUB_CACHE) / ("models--" + mid.replace("/", "--"))
    ref = root / "refs" / "main"
    if ref.exists():
        return ref.read_text().strip()
    snaps = [p.name for p in (root / "snapshots").iterdir()]
    assert len(snaps) == 1, f"ambiguous revisions for {mid}: {snaps}"
    return snaps[0]


def score(mid: str, items: pd.DataFrame, dest: Path, batch: int = 8):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(mid); tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(mid, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    texts = {q: chat(tok, user_text(r)) for q, r in items.iterrows()}
    sample = next(iter(texts.values()))
    # the prompt ends with "Answer: " (trailing space is its own token), so the next token is the bare letter
    enc_l = [tok.encode(L, add_special_tokens=False) for L in "ABCD"]
    ids = [e[-1] for e in enc_l]
    ctx_ok = all(len(e) == 1 for e in enc_l) and len(set(ids)) == 4
    print(mid, "letter ids", ids, "single-token distinct:", ctx_ok, flush=True)
    order = sorted(texts, key=lambda q: len(texts[q]))
    res = {}
    with torch.no_grad():
        for s in range(0, len(order), batch):
            chunk = order[s:s + batch]
            enc = tok([texts[q] for q in chunk], return_tensors="pt", padding=True).to("cuda")
            lg = model(**enc).logits[:, -1, ids].float().cpu().numpy()
            for q, v in zip(chunk, lg):
                res[q] = v.tolist()
    dest.write_text(json.dumps(res))
    rev = cached_revision(mid)
    dest.with_suffix(".meta.json").write_text(json.dumps({
        "model": mid, "revision": rev, "letters_single_token_distinct": ctx_ok, "prompt_sample": sample, "name_or_path": str(getattr(model.config, "_name_or_path", mid)), "dtype": "bfloat16", "tokenizer_class": type(tok).__name__,
        "letter_token_ids": ids, "n_items": len(res), "items_sha256": hashlib.sha256("\n".join(sorted(res)).encode()).hexdigest()}, indent=1))
    del model
    torch.cuda.empty_cache()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["calibration", "test"], required=True)
    ap.add_argument("--variant", choices=["primary", "alt"], default="primary")
    ap.add_argument("--models", nargs="+", default=MODELS)
    a = ap.parse_args()
    items = load_items(a.split, a.variant)
    print(a.split, a.variant, len(items), "items", flush=True)
    for mid in a.models:
        dest = OUT / mid.split("/")[-1] / f"{a.split}_{a.variant}.json"
        if dest.exists():
            print("cached", mid, flush=True)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        score(mid, items, dest)
        print("done", mid, flush=True)
