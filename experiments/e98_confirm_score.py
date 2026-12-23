"""E98 (protocol step P7): score one model on the confirmatory items under all three option orders (original plus the two hash-derived rotations of E95).
Run ONCE, only after reports/method_v1/protocol.md is marked frozen and committed. Logits stored mapped back to the original option order.
Output experiments/results/e98/<model>.json {item_id: [3 orders][logits A..D]}. No accuracy is computed here.
python experiments/e98_confirm_score.py --model gemma|qwen|llama [--wait]"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
from e95_order_pilot import MODELS, gpu_used_mib, rotate, shifts
OUT = ROOT / "experiments/results/e98"


class Row(dict):
    __getattr__ = dict.__getitem__


def main():
    import pyarrow.parquet  # noqa: F401  (before torch on this machine)
    import pandas as pd
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True, choices=MODELS); ap.add_argument("--wait", action="store_true"); a = ap.parse_args()
    assert "Status: FROZEN" in (ROOT / "reports/method_v1/protocol.md").read_text(encoding="utf-8"), "protocol is not frozen"
    df = pd.read_parquet(ROOT / "data/raw/method_v1/items.parquet")
    while gpu_used_mib() > 1500:
        if not a.wait: raise SystemExit("GPU busy")
        print("waiting for GPU", flush=True); time.sleep(600)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from e24_score import prompt, SYS0
    from e12_blend_score import cached_revision
    mid = MODELS[a.model]; rev = cached_revision(mid)
    tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token

    def make(row):
        if a.model != "gemma": return prompt(tok, row)
        user = str(row["question"]).strip() + "\n" + "\n".join(f"{L}. {row['option_' + L.lower()]}" for L in "ABCD")
        t = tok.apply_chat_template([{"role": "user", "content": SYS0 + "\n\n" + user}], tokenize=False, add_generation_prompt=True)
        if tok.bos_token and t.startswith(tok.bos_token): t = t[len(tok.bos_token):]
        return t + "Answer:"

    texts = {}
    for row in df.to_dict("records"):
        for o, s in enumerate((0,) + shifts(row["item_id"])): texts[f"{row['item_id']}#{o}"] = make(Row(rotate(row, s)))
    LET = [" A", " B", " C", " D"]; ids = [tok.encode(L, add_special_tokens=False) for L in LET]; assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 4; ids = [e[0] for e in ids]
    bad = sum(int(tok(t + L, add_special_tokens=False).input_ids != tok(t, add_special_tokens=False).input_ids + [i]) for t in list(texts.values())[::50] for L, i in zip(LET, ids)); assert bad == 0, bad
    OUT.mkdir(parents=True, exist_ok=True); partial = OUT / f"{a.model}.partial.json"; done = json.loads(partial.read_text(encoding="utf-8")) if partial.exists() else {}
    model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    tl = {k: len(tok(t, add_special_tokens=False).input_ids) for k, t in texts.items()}; assert max(tl.values()) <= 2048
    todo = sorted((k for k in texts if k not in done), key=lambda k: tl[k]); print("todo", len(todo), flush=True); n = s = 0; t0 = time.time()
    with torch.no_grad():
        while s < len(todo):
            bs = 1
            while bs < 8 and s + bs < len(todo) and (bs + 1) * tl[todo[s + bs]] <= 3000: bs += 1
            ch = todo[s:s + bs]; s += bs
            enc = tok([texts[k] for k in ch], return_tensors="pt", padding=True).to("cuda")
            lg = model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy(); assert np.isfinite(lg).all()
            for k, v in zip(ch, lg): done[k] = v.tolist()
            n += 1
            if n % 50 == 0: partial.write_text(json.dumps(done), encoding="utf-8"); print(len(done), round(time.time() - t0), flush=True)
    partial.write_text(json.dumps(done), encoding="utf-8")
    res = {i: [np.roll(done[f"{i}#{o}"], sh).tolist() for o, sh in enumerate((0,) + shifts(i))] for i in df.item_id}
    (OUT / f"{a.model}.json").write_text(json.dumps(res), encoding="utf-8")
    (OUT / f"{a.model}.meta.json").write_text(json.dumps({"model": mid, "revision": rev, "n": len(res), "token_check_mismatch": bad, "seconds_this_run": time.time() - t0}))
    print("done", len(res))


if __name__ == "__main__":
    main()
