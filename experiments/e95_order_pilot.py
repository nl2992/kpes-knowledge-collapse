"""E95 (go/no-go PILOT on development data): score a strong model on the 8,900 INCLUDE development items under two extra option orders.
Order 0 is the cached original (E45 Llama, E53 Qwen, E57 Gemma). Orders 1 and 2 are two different rotations fixed by a hash of the item ID, so no option keeps
its position between any two of the three orders. Logits are stored mapped back to the original option order. Resumable.
Output experiments/results/e95/<model>.json {item_id: [[order1 logits A..D], [order2 logits A..D]]}.
python experiments/e95_order_pilot.py --model gemma|qwen|llama [--wait]   (--wait polls until the GPU has room)"""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
MODELS = {"gemma": "unsloth/gemma-2-9b-it-bnb-4bit", "qwen": "unsloth/Qwen2.5-7B-Instruct-bnb-4bit", "llama": "unsloth/Llama-3.1-8B-Instruct-bnb-4bit"}
OUT = ROOT / "experiments/results/e95"


def shifts(item_id):
    return ((1, 2), (2, 3), (3, 1))[int(hashlib.sha256(str(item_id).encode()).hexdigest(), 16) % 3]


def rotate(row, s):
    r = dict(row)
    for i, L in enumerate("abcd"):
        r["option_" + L] = row["option_" + "abcd"[(i + s) % 4]]
    return r


def gpu_used_mib():
    return int(subprocess.check_output(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"]).split()[0])


def main():
    import pyarrow.parquet  # noqa: F401  (before torch on this machine)
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True, choices=MODELS); ap.add_argument("--wait", action="store_true"); a = ap.parse_args()
    import e31_diagnose as e31
    df, _ = e31.load_all(); assert df.item_id.is_unique
    while gpu_used_mib() > 1500:
        if not a.wait: raise SystemExit(f"GPU busy ({gpu_used_mib()} MiB used)")
        print("waiting for GPU", gpu_used_mib(), flush=True); time.sleep(600)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from e24_score import prompt, SYS0
    from e12_blend_score import cached_revision
    mid = MODELS[a.model]; rev = cached_revision(mid)
    OUT.mkdir(parents=True, exist_ok=True); f = OUT / f"{a.model}.json"; res = json.loads(f.read_text()) if f.exists() else {}
    tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token

    def make(row):
        if a.model != "gemma": return prompt(tok, row)
        user = str(row["question"]).strip() + "\n" + "\n".join(f"{L}. {row['option_' + L.lower()]}" for L in "ABCD")   # as E57: no system role in Gemma-2
        t = tok.apply_chat_template([{"role": "user", "content": SYS0 + "\n\n" + user}], tokenize=False, add_generation_prompt=True)
        if tok.bos_token and t.startswith(tok.bos_token): t = t[len(tok.bos_token):]
        return t + "Answer:"

    class Row(dict):
        __getattr__ = dict.__getitem__
    texts = {}
    for _, row in df.iterrows():
        for o, s in enumerate(shifts(row.item_id), 1): texts[f"{row.item_id}#{o}"] = make(Row(rotate(row.to_dict(), s)))
    LET = [" A", " B", " C", " D"]; ids = [tok.encode(L, add_special_tokens=False) for L in LET]; assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 4; ids = [e[0] for e in ids]
    bad = sum(int(tok(t + L, add_special_tokens=False).input_ids != tok(t, add_special_tokens=False).input_ids + [i]) for t in list(texts.values())[:300] for L, i in zip(LET, ids)); assert bad == 0, bad
    model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    partial = OUT / f"{a.model}.partial.json"; done = json.loads(partial.read_text()) if partial.exists() else {}
    tl = {k: min(len(tok(t, add_special_tokens=False).input_ids), 2048) for k, t in texts.items()}
    todo = sorted((k for k in texts if k not in done), key=lambda k: tl[k]); print("todo", len(todo), flush=True); n = s = 0; t0 = time.time()
    with torch.no_grad():
        while s < len(todo):
            bs = 1
            while bs < 8 and s + bs < len(todo) and (bs + 1) * tl[todo[s + bs]] <= 3000: bs += 1
            ch = todo[s:s + bs]; s += bs
            enc = tok([texts[k] for k in ch], return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
            lg = model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy(); assert np.isfinite(lg).all()
            for k, v in zip(ch, lg): done[k] = v.tolist()
            n += 1
            if n % 50 == 0: partial.write_text(json.dumps(done)); print(len(done), round(time.time() - t0), flush=True)
    partial.write_text(json.dumps(done))
    for _, row in df.iterrows():   # map rotated letters back to the original options: new position i held original option (i + s) % 4
        res[str(row.item_id)] = [np.roll(done[f"{row.item_id}#{o}"], sh).tolist() for o, sh in enumerate(shifts(row.item_id), 1)]
    f.write_text(json.dumps(res)); (OUT / f"{a.model}.meta.json").write_text(json.dumps({"model": mid, "revision": rev, "n": len(res), "token_check_mismatch": bad, "seconds": time.time() - t0}))
    print("done", len(res))


if __name__ == "__main__":
    main()
