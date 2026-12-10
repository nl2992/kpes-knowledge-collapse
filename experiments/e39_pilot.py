"""E39 verification pilot scorer (reports/upgrade_v3/e39_protocol.md). Local logit verifiers, development data only.
python experiments/e39_pilot.py --n 1500 --models tiiuae/Falcon3-3B-Instruct ...   [--smoke 20]
Output: experiments/results/e39/<model>.json {pair_row: {v1_a0,v1_a1,v2_01,v2_10,v5:[4]}} + cache + meta."""
import argparse, json, re, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
from kpes.verification import prompts  # noqa: E402
from kpes.verification.cache import VerifierCache  # noqa: E402
from kpes.verification.cost import Ledger  # noqa: E402
from e12_blend_score import DATE, cached_revision  # noqa: E402
OUT = ROOT / "experiments/results/e39"; CAP = 25000
SYS = "You are a careful expert on regional and cultural knowledge. Answer with a single word or letter."


def chat(tok, user):
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": user.rsplit("\nAnswer:", 1)[0]}]
    try: t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except Exception: t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    return re.sub(r"Today Date: \d{2} \w+ \d{4}", f"Today Date: {DATE}", t) + "Answer:"


def main():
    import torch, e31_diagnose as e31
    from transformers import AutoModelForCausalLM, AutoTokenizer
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=1500); ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--smoke", type=int, default=0); ap.add_argument("--batch", type=int, default=8); a = ap.parse_args()
    df, _ = e31.load_all()
    z = np.load(ROOT / "experiments/e31_pairs.npz", allow_pickle=True); c = {str(n): z["pairs"][:, k] for k, n in enumerate(z["names"])}
    rows = np.random.default_rng(0).choice(len(c["i"]), a.n, replace=False)
    if a.smoke: rows = rows[:a.smoke]
    OUT.mkdir(parents=True, exist_ok=True)
    for mid in a.models:
        name = mid.split("/")[-1] + ("_smoke" if a.smoke else ""); rev = cached_revision(mid)
        tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
        model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
        cache = VerifierCache(OUT / f"{name}.cache.json"); led = Ledger(); reqs = []   # (row, tag, text, labels)
        for r in rows:
            row = df.iloc[int(c["i"][r])]; a0, a1 = int(c["a0"][r]), int(c["a1"][r])
            for tag, (u, lab) in (("v1_a0", prompts.v1(row, a0)), ("v1_a1", prompts.v1(row, a1)), ("v2_01", prompts.v2(row, a0, a1)),
                                  ("v2_10", prompts.v2(row, a1, a0)), ("v5", prompts.v5(row))):
                reqs.append((int(r), tag, chat(tok, u), lab))
        assert len(reqs) <= CAP, "cap exceeded"
        def ids(lab):
            e = [tok.encode(l, add_special_tokens=False) for l in lab]; assert all(len(x) == 1 for x in e) and len({x[0] for x in e}) == len(e), (mid, lab); return [x[0] for x in e]
        todo = [q for q in reqs if VerifierCache.key(mid, rev, q[2], q[3]) not in cache.d]
        todo.sort(key=lambda q: len(q[2]))
        with torch.no_grad():
            for s in range(0, len(todo), a.batch):
                ch = todo[s:s + a.batch]
                enc = tok([q[2] for q in ch], return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
                lg = model(**enc, logits_to_keep=1).logits[:, -1].float().cpu()
                for q, l in zip(ch, lg):
                    cache.get_or_compute(VerifierCache.key(mid, rev, q[2], q[3]), lambda l=l, q=q: l[ids(q[3])].tolist())
                    led.add(q[1], int(enc.attention_mask.sum() / len(ch)))
                if (s // a.batch) % 50 == 0: cache.save(); print(name, s, len(todo), flush=True)
        cache.save()
        res = {str(r): {} for r in rows}
        for r, tag, t, lab in reqs: res[str(r)][tag] = cache.d[VerifierCache.key(mid, rev, t, lab)]
        (OUT / f"{name}.json").write_text(json.dumps(res))
        (OUT / f"{name}.meta.json").write_text(json.dumps({"model": mid, "revision": rev, "n_pairs": len(rows), "passes_new": led.calls, "passes_total": len(reqs), "prompt_tokens_new": led.prompt_tokens, "by_method": led.by_method}))
        print("done", name, led.calls, flush=True); del model; torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
