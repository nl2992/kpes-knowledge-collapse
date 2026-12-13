"""E61 scorer (reports/upgrade_v3/e61_protocol.md; extension of E59 on 400 disjoint items). Scores 23 non-identity option permutations of 400 new E48 items for the 4 frozen models.
python experiments/e59_score.py [--models ...]. Output experiments/results/e61/<model>.json {item|permindex: [logit_A..D displayed]} + meta. Resumable."""
import argparse, hashlib, itertools, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pyarrow.parquet  # noqa: F401
import e48_score as S
ROOT = S.ROOT; OUT = ROOT / "experiments/results/e61"; PERMS = list(itertools.permutations(range(4))); assert PERMS[0] == (0, 1, 2, 3)
def sample_items(df):
    rng = np.random.default_rng(20261213); used = set((ROOT / 'experiments/e59_items.txt').read_text().split('\n')); by = {l: list(rng.permutation(sorted(i for i in df.item_id[df.language == l] if i not in used))) for l in sorted(df.language.unique())}
    out = []
    while len(out) < 400:
        for l in sorted(by):
            if by[l] and len(out) < 400: out.append(by[l].pop())
    return out
def main():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from e24_score import prompt
    from e12_blend_score import cached_revision
    ap = argparse.ArgumentParser(); ap.add_argument("--models", nargs="+", default=S.MODELS[::-1]); a = ap.parse_args()
    df = S.build_df().set_index("item_id", drop=False); items = sample_items(df.reset_index(drop=True).set_index("item_id", drop=False))
    (ROOT / "experiments/e61_items.txt").write_text("\n".join(items)); print("items sha256", hashlib.sha256("\n".join(items).encode()).hexdigest(), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    def perm_row(i, pi):
        r = df.loc[i].copy(); o = [df.loc[i]["option_" + c] for c in "abcd"]
        for j in range(4): r["option_" + "abcd"[j]] = o[PERMS[pi][j]]
        return r
    keys = [(i, pi) for i in items for pi in range(1, 24)]; assert len(keys) * 4 <= 37000
    for mid in a.models:
        name = mid.split("/")[-1]; f = OUT / f"{name}.json"; res = json.loads(f.read_text()) if f.exists() else {}
        if len(res) == len(keys): print("cached", name); continue
        rev = cached_revision(mid); tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
        model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
        LET = [" A", " B", " C", " D"]; ids = [tok.encode(L, add_special_tokens=False) for L in LET]; assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 4; ids = [e[0] for e in ids]
        texts = {f"{i}|{pi}": prompt(tok, perm_row(i, pi)) for i, pi in keys}
        bad = sum(int(tok(t + L, add_special_tokens=False).input_ids != tok(t, add_special_tokens=False).input_ids + [x]) for t in list(texts.values())[::10] for L, x in zip(LET, ids)); assert bad == 0, f"contextual token mismatch {name}: {bad}"
        tl = {k: min(len(tok(t, add_special_tokens=False).input_ids), 2048) for k, t in texts.items()}
        todo = sorted((k for k in texts if k not in res), key=lambda k: tl[k]); print(name, "todo", len(todo), flush=True); n = s = 0
        with torch.no_grad():
            while s < len(todo):
                bs = 1
                while bs < 8 and s + bs < len(todo) and (bs + 1) * tl[todo[s + bs]] <= 3000: bs += 1
                ch = todo[s:s + bs]; s += bs
                enc = tok([texts[k] for k in ch], return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
                lg = model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy(); assert np.isfinite(lg).all()
                for k, v in zip(ch, lg): res[k] = v.tolist()
                n += 1
                if n % 25 == 0: f.write_text(json.dumps(res)); print(name, len(res), flush=True)
        assert len(res) == len(keys); f.write_text(json.dumps(res))
        (OUT / f"{name}.meta.json").write_text(json.dumps({"model": mid, "revision": rev, "n": len(res), "token_check_mismatch": bad}))
        del model; torch.cuda.empty_cache(); print("done", name, flush=True)
if __name__ == "__main__": main()
