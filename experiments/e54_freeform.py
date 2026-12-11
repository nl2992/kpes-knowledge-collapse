"""E54 free-form arm generation (reports/upgrade_v3/e54_free_form_protocol.md). 5 models x the 200 E16 items, greedy, few-shot (frozen examples), 48 tokens, newline stop.
Resumable per model; writes data/raw/blend/e54/<model>.json. python experiments/e54_freeform.py [--models ...]"""
import argparse, json, re, sys, time
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e16_pilot import norm  # noqa: E402
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "data/raw/blend/e54"; SRC = ROOT / "data/raw/blend/e16_pilot/sample.json"; EX = ROOT / "data/raw/blend/e16_pilot_v2/examples.json"
MODELS = ["unsloth/Qwen2.5-7B-Instruct-bnb-4bit", "unsloth/Llama-3.1-8B-Instruct-bnb-4bit", "Qwen/Qwen2.5-3B-Instruct", "microsoft/Phi-4-mini-instruct", "HuggingFaceTB/SmolLM3-3B"]

class NL:  # implementation note: replaces generate(stop_strings) (slow vocab-table build per call); stops once the generated text contains a newline; greedy outputs unchanged
    def __init__(self, tok, start): self.tok, self.start = tok, start
    def __call__(self, input_ids, scores, **kw): return chr(10) in self.tok.decode(input_ids[0, self.start:], skip_special_tokens=True)
def main():
    import pyarrow.parquet  # noqa: F401
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteriaList
    from e12_blend_score import cached_revision
    ap = argparse.ArgumentParser(); ap.add_argument("--models", nargs="+", default=MODELS); a = ap.parse_args(); OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_json(SRC); ex = json.load(open(EX, encoding="utf-8"))
    for mid in a.models:
        name = mid.split("/")[-1]; f = OUT / f"{name}.json"; res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        if len(res) == len(df): print("cached", name); continue
        rev = cached_revision(mid); tok = AutoTokenizer.from_pretrained(mid, revision=rev)
        model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval(); t0 = time.time()
        for _, r in df.iterrows():
            key = f"{r.country}|{r.id}"
            if key in res: continue
            msgs = [{"role": "system", "content": "Answer with a short phrase in the language of the question. Reply with only the answer."}]
            for e in ex[r.country]: msgs += [{"role": "user", "content": e["q"]}, {"role": "assistant", "content": e["a"]}]
            msgs.append({"role": "user", "content": r.question})
            enc = tok(tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False), return_tensors="pt", add_special_tokens=False).to("cuda")
            with torch.no_grad(): out = model.generate(**enc, max_new_tokens=48, do_sample=False, stop_strings=["\n"], tokenizer=tok, pad_token_id=tok.pad_token_id or tok.eos_token_id)
            n = out.shape[1] - enc.input_ids.shape[1]; g = tok.decode(out[0, enc.input_ids.shape[1]:], skip_special_tokens=True)
            res[key] = {"gen": g, "truncated": bool(n >= 48 and "\n" not in g)}
            if len(res) % 25 == 0: f.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8"); print(name, len(res), round(time.time() - t0), "s", flush=True)
        f.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8"); (OUT / f"{name}.meta.json").write_text(json.dumps({"model": mid, "revision": rev, "n": len(res)}))
        del model; torch.cuda.empty_cache(); print("done", name, flush=True)

if __name__ == "__main__": main()
