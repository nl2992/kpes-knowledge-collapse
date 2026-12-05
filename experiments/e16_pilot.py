"""E16 pilot (reports/e16_protocol.md): 200 questions, Qwen3-1.7B, greedy, max_new_tokens 24.
python experiments/e16_pilot.py --build   # CPU: build and freeze the 200-item sample, report filter losses
python experiments/e16_pilot.py --run     # GPU: generate, match, write data/raw/blend/e16_pilot/ (15 min wall cap)"""
import argparse, json, re, time, unicodedata
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BL = ROOT / "external" / "BLEnD" / "data"
OUT = ROOT / "data" / "raw" / "blend" / "e16_pilot"
NA = re.compile(r"not applicable|n/a|^na$|no answer|none|there is no|doesn'?t|does not", re.I)


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKC", str(t)).casefold()
    t = "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() else c for c in t)
    t = re.sub(r"\s+", " ", t).strip(" \t\n.,;:!?\"'()[]{}-")
    return t


def build():
    rng = np.random.default_rng(20261207); rows = []; loss = {}
    for qf in sorted((BL / "questions").glob("*_questions.csv")):
        c = qf.name.replace("_questions.csv", "")
        q = pd.read_csv(qf, encoding="utf-8"); ann = json.load(open(BL / "annotations" / f"{c}_data.json", encoding="utf-8"))
        keep = []
        for _, r in q.iterrows():
            if not isinstance(r["Question"], str) or not r["Question"].strip() or r["ID"] not in ann: continue
            groups = [g for g in ann[r["ID"]]["annotations"] if g["count"] >= 2]
            gold = sorted({norm(a) for g in groups for a in g["answers"]} - {""})
            if not gold: continue
            na = max([g["count"] for g in ann[r["ID"]]["annotations"] if any(NA.search(str(a)) for a in g["answers"])] or [0])
            sub = max([g["count"] for g in ann[r["ID"]]["annotations"] if not any(NA.search(str(a)) for a in g["answers"])] or [0])
            if na >= sub: continue
            keep.append({"country": c, "id": r["ID"], "topic": r["Topic"], "question": r["Question"], "gold": gold})
        loss[c] = 500 - len(keep)
        rng.shuffle(keep); per_topic = {}; pick = []
        for k in keep:
            if per_topic.get(k["topic"], 0) < 3: pick.append(k); per_topic[k["topic"]] = per_topic.get(k["topic"], 0) + 1
        rows += pick[:13 if c in ("Algeria", "Assam", "Azerbaijan", "China", "Ethiopia", "Greece", "Indonesia", "Iran") else 12]
    df = pd.DataFrame(rows).iloc[:200] if len(rows) >= 200 else pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_json(OUT / "sample.json", orient="records", force_ascii=False, indent=1)
    print(len(df), "items; dropped per country:", loss); print(df.country.value_counts().to_dict())


def run():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
    from e12_blend_score import cached_revision
    mid = "Qwen/Qwen3-1.7B"; rev = cached_revision(mid)
    df = pd.read_json(OUT / "sample.json"); tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    res, t0 = [], time.time()
    for i, r in df.iterrows():
        if time.time() - t0 > 900: print("wall cap hit at", i); break
        msgs = [{"role": "system", "content": "Answer with a short phrase in the language of the question."}, {"role": "user", "content": r.question}]
        txt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        enc = tok(txt, return_tensors="pt").to("cuda")
        with torch.no_grad(): out = model.generate(**enc, max_new_tokens=24, do_sample=False)
        g = tok.decode(out[0, enc.input_ids.shape[1]:], skip_special_tokens=True)
        first = re.split(r"[\n。.!?]", g.strip())[0] if g.strip() else ""
        n = len(out[0]) - enc.input_ids.shape[1]
        res.append({"country": r.country, "id": r.id, "gen": g, "match": norm(first) in set(r.gold), "empty": not g.strip(), "truncated": n >= 24})
    d = pd.DataFrame(res); d.to_json(OUT / "generations.json", orient="records", force_ascii=False, indent=1)
    print("n", len(d), "seconds", round(time.time() - t0), "match", d.match.mean(), "empty", d["empty"].mean(), "trunc", d.truncated.mean())
    print(d.groupby("country").match.mean().round(2).to_dict())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--build", action="store_true"); ap.add_argument("--run", action="store_true"); a = ap.parse_args()
    if a.build: build()
    if a.run: run()
