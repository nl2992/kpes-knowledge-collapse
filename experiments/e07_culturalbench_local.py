"""E7: CulturalBench-Easy answered by small open-weight instruct models on the local GPU.

Scoring by option-letter probability (no generation): the question and options go through the model's
chat template, the assistant turn starts with "Answer: ", and the answer is the letter among A-D with the
highest next-token logit. Models load in bfloat16 (fit an 8 GB GPU up to ~4B parameters).
Output: data/raw/culturalbench/responses/local/<model>/answers.json ({data_idx: letter}); cached models
are skipped.

Requires torch (CUDA), transformers, accelerate in the active environment.
Usage: uv run python -I experiments/e07_culturalbench_local.py [--models Qwen/Qwen2.5-1.5B-Instruct ...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "culturalbench"
OUT = RAW / "responses" / "local"
DEFAULT = [
    "Qwen/Qwen2.5-1.5B-Instruct", "Qwen/Qwen2.5-3B-Instruct", "Qwen/Qwen3-1.7B",
    "HuggingFaceTB/SmolLM2-1.7B-Instruct", "allenai/OLMo-2-0425-1B-Instruct", "microsoft/Phi-4-mini-instruct",
    "ibm-granite/granite-3.3-2b-instruct", "tiiuae/Falcon3-3B-Instruct", "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B",
]
SYSTEM = "Answer the multiple-choice question about cultural knowledge with a single letter: A, B, C or D."


def prompt(tok, r) -> str:
    q = (f"{r.prompt_question}\nA. {r.prompt_option_a}\nB. {r.prompt_option_b}\n"
         f"C. {r.prompt_option_c}\nD. {r.prompt_option_d}")
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}]
    try:
        text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except Exception:
        text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    return text + "Answer: "


@torch.no_grad()
def score(model_id: str, df: pd.DataFrame, batch: int = 8) -> dict:
    tok = AutoTokenizer.from_pretrained(model_id)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.bfloat16, device_map="cuda").eval()
    letter_ids = [tok.encode(L, add_special_tokens=False)[-1] for L in "ABCD"]
    out = {}
    rows = list(df.itertuples())
    for s in range(0, len(rows), batch):
        chunk = rows[s:s + batch]
        enc = tok([prompt(tok, r) for r in chunk], return_tensors="pt", padding=True).to("cuda")
        logits = model(**enc).logits[:, -1, letter_ids]
        for r, k in zip(chunk, logits.argmax(-1).tolist()):
            out[int(r.data_idx)] = "ABCD"[k]
    del model
    torch.cuda.empty_cache()
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=DEFAULT)
    a = ap.parse_args()
    df = pd.read_csv(RAW / "CulturalBench-Easy.csv")
    for mid in a.models:
        dest = OUT / mid.split("/")[-1] / "answers.json"
        if dest.exists():
            print("cached", mid)
            continue
        try:
            ans = score(mid, df)
        except Exception as e:  # download/load failure: report and continue with the next model
            print(f"{mid}: FAILED {type(e).__name__}: {str(e)[:200]}", flush=True)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(ans), encoding="utf-8")
        acc = (df.set_index("data_idx").answer == pd.Series(ans)).mean()
        print(f"{mid}: {len(ans)} answers, accuracy {acc:.3f}", flush=True)


if __name__ == "__main__":
    main()
