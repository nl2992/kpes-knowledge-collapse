"""E89: generative-aggregation pilot with measured cost. Llama-3.1-8B (4-bit) reads the question, the options and the three INCLUDE members' answers (letters, no scores) and answers once.
Scores 8,900 items (one pass each); output experiments/results/e89/agg.json {item_id: [logit_A..D]} plus wall-clock and token counts. Analysis in e89_analysis.py."""
import json, sys, time, re
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
MID = "unsloth/Llama-3.1-8B-Instruct-bnb-4bit"; OUT = ROOT / "experiments/results/e89"; NAMES = ["Model 1", "Model 2", "Model 3"]


def main():
    import pyarrow.parquet  # noqa: F401
    import e31_diagnose as e31
    df, L = e31.load_all()
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from e14_presentations import SYS0
    from e12_blend_score import cached_revision, DATE
    OUT.mkdir(parents=True, exist_ok=True); f = OUT / "agg.json"; res = json.loads(f.read_text()) if f.exists() else {}
    rev = cached_revision(MID); tok = AutoTokenizer.from_pretrained(MID, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MID, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    ids = [tok.encode(" " + c, add_special_tokens=False)[0] for c in "ABCD"]
    texts = {}
    for r, row in df.iterrows():
        votes = "\n".join(f"{NAMES[m]} answered {'ABCD'[int(np.argmax(L[r, m]))]}." for m in range(3))
        user = f"{str(row.question).strip()}\n" + "\n".join(f"{c}. {row['option_' + c.lower()]}" for c in "ABCD") + f"\n\nThree other models answered this question.\n{votes}\nGive the final answer."
        t = tok.apply_chat_template([{"role": "system", "content": SYS0}, {"role": "user", "content": user}], tokenize=False, add_generation_prompt=True)
        texts[row.item_id] = re.sub(r"Today Date: \d{2} \w+ \d{4}", f"Today Date: {DATE}", t) + "Answer:"
    tl = {k: min(len(tok(t, add_special_tokens=False).input_ids), 2048) for k, t in texts.items()}
    todo = sorted((k for k in texts if k not in res), key=lambda k: tl[k]); print("todo", len(todo), flush=True)
    t0 = time.time(); s = 0; n = 0
    with torch.no_grad():
        while s < len(todo):
            bs = 1
            while bs < 8 and s + bs < len(todo) and (bs + 1) * tl[todo[s + bs]] <= 3000: bs += 1
            ch = todo[s:s + bs]; s += bs
            enc = tok([texts[k] for k in ch], return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
            lg = model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy()
            for k, v in zip(ch, lg): res[k] = v.tolist()
            n += 1
            if n % 50 == 0: f.write_text(json.dumps(res)); print(len(res), flush=True)
    f.write_text(json.dumps(res)); (OUT / "meta.json").write_text(json.dumps({"model": MID, "revision": rev, "n": len(res), "seconds_this_run": time.time() - t0, "tokens_scored": int(sum(tl.values())), "passes": len(todo)})); print("done", len(res))


if __name__ == "__main__":
    main()
