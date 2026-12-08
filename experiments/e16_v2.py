"""E16 pilot v2 (reports/e16_protocol.md v2/v2.1). Same 200 items and model as v1; 3 few-shot examples per country (first 3 by ID outside the sample,
sharing no numeric template id with any sampled item), max_new_tokens 48, greedy, newline stop, 15-min wall cap.
python experiments/e16_v2.py --examples ; python experiments/e16_v2.py --run"""
import argparse, json, re, sys, time
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e16_pilot import BL, norm, NA  # noqa: E402
OUT = Path(__file__).resolve().parents[1] / "data/raw/blend/e16_pilot_v2"; SRC = Path(__file__).resolve().parents[1] / "data/raw/blend/e16_pilot/sample.json"
num = lambda i: i.rsplit("-", 1)[-1]

def examples():
    s = pd.read_json(SRC); banned = {num(i) for i in s.id}; ids = set(s.id); ex = {}
    for c in sorted(s.country.unique()):
        q = pd.read_csv(BL / "questions" / f"{c}_questions.csv", encoding="utf-8"); ann = json.load(open(BL / "annotations" / f"{c}_data.json", encoding="utf-8")); pick = []
        for _, r in q.sort_values("ID").iterrows():
            if r.ID in ids or num(r.ID) in banned or r.ID not in ann or not isinstance(r.Question, str): continue
            g = [x for x in ann[r.ID]["annotations"] if x["count"] >= 2 and not any(NA.search(str(a)) for a in x["answers"])]
            if not g: continue
            top = max(g, key=lambda x: x["count"]); pick.append({"q": r.Question, "a": str(top["answers"][0])})
            if len(pick) == 3: break
        ex[c] = pick
    OUT.mkdir(parents=True, exist_ok=True); (OUT / "examples.json").write_text(json.dumps(ex, ensure_ascii=False, indent=1), encoding="utf-8"); print({c: len(v) for c, v in ex.items()})

def run():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria
    from e12_blend_score import cached_revision
    mid = "Qwen/Qwen3-1.7B"; rev = cached_revision(mid); df = pd.read_json(SRC); ex = json.load(open(OUT / "examples.json", encoding="utf-8"))
    tok = AutoTokenizer.from_pretrained(mid, revision=rev)
    model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    res, t0 = [], time.time()
    for i, r in df.iterrows():
        if time.time() - t0 > 900: print("wall cap at", i); break
        msgs = [{"role": "system", "content": "Answer with a short phrase in the language of the question. Reply with only the answer."}]
        for e in ex[r.country]: msgs += [{"role": "user", "content": e["q"]}, {"role": "assistant", "content": e["a"]}]
        msgs.append({"role": "user", "content": r.question})
        enc = tok(tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False), return_tensors="pt").to("cuda")
        nl = [t for t in range(0) ]
        with torch.no_grad(): out = model.generate(**enc, max_new_tokens=48, do_sample=False, stop_strings=["\n"], tokenizer=tok)
        n = out.shape[1] - enc.input_ids.shape[1]; g = tok.decode(out[0, enc.input_ids.shape[1]:], skip_special_tokens=True)
        first = g.strip().split("\n")[0].strip() if g.strip() else ""
        gold = set(r.gold); m = norm(re.split(r"[。.!?]", first)[0]) in gold
        cont = any((a in norm(first)) if not a.isascii() or not re.fullmatch(r"\w+", a) else bool(re.search(rf"(?<!\w){re.escape(a)}(?!\w)", norm(first))) for a in gold if a and not a.isdigit()) if first else False
        res.append({"country": r.country, "id": r.id, "gen": g, "match": m, "contain_secondary": bool(cont), "empty": not g.strip(), "truncated": n >= 48 and "\n" not in g})
    d = pd.DataFrame(res); d.to_json(OUT / "generations.json", orient="records", force_ascii=False, indent=1)
    print("n", len(d), "sec", round(time.time() - t0), "match", round(d.match.mean(), 3), "contain", round(d.contain_secondary.mean(), 3), "empty", round(d["empty"].mean(), 3), "trunc", round(d.truncated.mean(), 3))
    pc = d.groupby("country").match.mean().round(2).to_dict(); print(pc, "zero countries:", [c for c, v in pc.items() if v == 0])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--examples", action="store_true"); ap.add_argument("--run", action="store_true"); a = ap.parse_args()
    if a.examples: examples()
    if a.run: run()
