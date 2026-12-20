"""E85: question-aware identification with a direct-answer control (reports/upgrade_v4/e85_protocol.md, frozen before scoring). Scores QC and C judge arms with Llama-3.1-8B (4-bit)
on the 6,546 E31 challenger pairs; resumable. Output experiments/results/e85/judge.json {item_id|arm: [logit_x, logit_y]} (logits of the two candidate letters, original option letters in arm QC)."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
MID = "unsloth/Llama-3.1-8B-Instruct-bnb-4bit"; OUT = ROOT / "experiments/results/e85"


def main():
    import pyarrow.parquet  # noqa: F401
    import e31_diagnose as e31
    df, _ = e31.load_all()
    z = np.load(ROOT / "experiments/e31_pairs.npz", allow_pickle=True); N = [str(n) for n in z["names"]]; P = z["pairs"]
    item = P[:, N.index("i")].astype(int); a0 = P[:, N.index("a0")].astype(int); a1 = P[:, N.index("a1")].astype(int)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from e24_score import SYS0, DATE
    from e12_blend_score import cached_revision
    import re
    OUT.mkdir(parents=True, exist_ok=True); f = OUT / "judge.json"; res = json.loads(f.read_text()) if f.exists() else {}
    rev = cached_revision(MID); tok = AutoTokenizer.from_pretrained(MID, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MID, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    LET = "ABCD"; ids = {L: tok.encode(" " + L, add_special_tokens=False) for L in LET}; assert all(len(v) == 1 for v in ids.values()); ids = {L: v[0] for L, v in ids.items()}

    def chat(user):
        msgs = [{"role": "system", "content": SYS0}, {"role": "user", "content": user}]
        t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        return re.sub(r"Today Date: \d{2} \w+ \d{4}", f"Today Date: {DATE}", t) + "Answer:"
    jobs = {}
    rng = np.random.default_rng(85)
    for r in range(len(item)):
        row = df.iloc[item[r]]; x, y = LET[a0[r]], LET[a1[r]]; first, second = (x, y) if rng.random() < 0.5 else (y, x)
        opts = "\n".join(f"{L}. {row['option_' + L.lower()]}" for L in LET)
        qc = f"{str(row.question).strip()}\n{opts}\n\nTwo of the options are being considered, {first} and {second}. Which one is the correct answer? Reply with the letter {first} or {second}."
        co = f"Two candidate answers to an exam question are given. Which is more likely to be correct?\n{first}. {row['option_' + first.lower()]}\n{second}. {row['option_' + second.lower()]}\nReply with the letter {first} or {second}."
        jobs[f"{r}|QC"] = (chat(qc), x, y); jobs[f"{r}|C"] = (chat(co), x, y)
    tl = {k: min(len(tok(v[0], add_special_tokens=False).input_ids), 2048) for k, v in jobs.items()}
    todo = sorted((k for k in jobs if k not in res), key=lambda k: tl[k]); print("todo", len(todo), flush=True); n = 0; s = 0
    with torch.no_grad():
        while s < len(todo):
            bs = 1
            while bs < 8 and s + bs < len(todo) and (bs + 1) * tl[todo[s + bs]] <= 3000: bs += 1
            ch = todo[s:s + bs]; s += bs
            enc = tok([jobs[k][0] for k in ch], return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
            lg = model(**enc, logits_to_keep=1).logits[:, -1, :].float().cpu().numpy()
            for k, v in zip(ch, lg): res[k] = [float(v[ids[jobs[k][1]]]), float(v[ids[jobs[k][2]]])]
            n += 1
            if n % 50 == 0: f.write_text(json.dumps(res)); print(len(res), flush=True)
    f.write_text(json.dumps(res)); (OUT / "judge.meta.json").write_text(json.dumps({"model": MID, "revision": rev, "n": len(res)})); print("done", len(res))


if __name__ == "__main__":
    main()
