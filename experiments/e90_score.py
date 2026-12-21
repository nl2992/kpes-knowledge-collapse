"""E90: score the 12 cached models on MMLU-Pro (TIGER-Lab, 12,032 test items, 10 options), a benchmark no earlier experiment used.
Protocol reports/upgrade_v4/e90_protocol.md. Resumable, token-budget batching, zero-shot chat prompt (E24 style), letter logits A..J.
python experiments/e90_score.py [--models ...] [--limit N]. Output experiments/results/e90/<model>.json {question_id: [10 logits]}."""
import argparse, glob, json, re, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "experiments/results/e90"
sys.path.insert(0, str(Path(__file__).resolve().parent))
MODELS = ["Qwen/Qwen2.5-1.5B-Instruct", "Qwen/Qwen2.5-3B-Instruct", "Qwen/Qwen3-1.7B", "microsoft/Phi-4-mini-instruct", "HuggingFaceTB/SmolLM3-3B",
          "HuggingFaceTB/SmolLM2-1.7B-Instruct", "ibm-granite/granite-3.3-2b-instruct", "tiiuae/Falcon3-3B-Instruct",
          "unsloth/Qwen2.5-7B-Instruct-bnb-4bit", "unsloth/Llama-3.1-8B-Instruct-bnb-4bit", "unsloth/gemma-2-9b-it-bnb-4bit", "unsloth/mistral-7b-instruct-v0.3-bnb-4bit"]
L10 = "ABCDEFGHIJ"
SYS = "Answer the multiple-choice question with the letter of the correct option."


def load():
    p = glob.glob(str(Path.home() / ".cache/huggingface/hub/datasets--TIGER-Lab--MMLU-Pro/snapshots/*/data/test-*.parquet"))[0]
    d = pd.read_parquet(p); assert len(d) == 12032 and d.question_id.is_unique; return d.reset_index(drop=True)


def prompt(tok, r):
    opts = list(r.options)
    user = str(r.question).strip() + "\n" + "\n".join(f"{L}. {o}" for L, o in zip(L10, opts))
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": user}]
    try: t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except Exception:
        try: t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        except Exception:
            msgs = [{"role": "user", "content": SYS + "\n\n" + user}]; t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    t = re.sub(r"Today Date: \d{2} \w+ \d{4}", "Today Date: 01 January 2026", t)
    return t + "Answer:"


def main():
    import pyarrow.parquet  # noqa: F401
    import numpy as np, torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from e12_blend_score import cached_revision
    ap = argparse.ArgumentParser(); ap.add_argument("--models", nargs="+", default=MODELS); ap.add_argument("--limit", type=int, default=0); a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True); df = load()
    if a.limit: df = df.iloc[:a.limit]
    for mid in a.models:
        name = mid.split("/")[-1]; f = OUT / f"{name}.json"; res = json.loads(f.read_text()) if f.exists() else {}
        if all(str(q) in res for q in df.question_id): print("cached", name); continue
        rev = cached_revision(mid); tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
        kw = {} if "bnb" in mid else {"dtype": torch.bfloat16}
        model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, device_map="cuda", **kw).eval()
        ids = [tok.encode(" " + L, add_special_tokens=False) for L in L10]; assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 10, (name, ids); ids = [e[0] for e in ids]
        texts = {str(r.question_id): prompt(tok, r) for r in df.itertuples()}
        bad = sum(int(tok(t + " " + L, add_special_tokens=False).input_ids != tok(t, add_special_tokens=False).input_ids + [i]) for t in list(texts.values())[::40] for L, i in zip(L10, ids)); print(name, "token mismatches", bad, flush=True)
        tl = {k: min(len(tok(t, add_special_tokens=False).input_ids), 1536) for k, t in texts.items()}
        todo = sorted((k for k in texts if k not in res), key=lambda k: tl[k]); print(name, "todo", len(todo), flush=True); n = 0; s = 0
        with torch.no_grad():
            while s < len(todo):
                bs = 1
                while bs < 8 and s + bs < len(todo) and (bs + 1) * tl[todo[s + bs]] <= 3000: bs += 1
                ch = todo[s:s + bs]; s += bs
                enc = tok([texts[k] for k in ch], return_tensors="pt", padding=True, truncation=True, max_length=1536).to("cuda")
                lg = model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy(); assert np.isfinite(lg).all()
                for k, v in zip(ch, lg): res[k] = v.tolist()
                n += 1
                if n % 50 == 0: f.write_text(json.dumps(res)); print(name, len(res), flush=True)
        f.write_text(json.dumps(res))
        (OUT / f"{name}.meta.json").write_text(json.dumps({"model": mid, "revision": rev, "n": len(res), "token_check_mismatch": bad, "truncate": 1536}))
        del model; torch.cuda.empty_cache(); print("done", name, flush=True)


if __name__ == "__main__":
    main()
