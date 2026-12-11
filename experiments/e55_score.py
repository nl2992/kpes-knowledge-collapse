"""E55 scorer (reports/upgrade_v3/e55_reliability_protocol.md). Natural scoring convention of E14-S; 3 frozen top-k members; two stages under a hard 20,000-pass cap.
python experiments/e55_score.py --stage 1     (all 1,296 items, f=0, r=0..3)
python experiments/e55_score.py --stage 2     (applies the frozen screen to stage-1 logits, then scores f=1,2 x r=0..3 for candidates)
Outputs data/raw/blend/e55/<model>/stage{1,2}.json {"mcqid|r|f": [logit_A..D]} (letters as displayed) and experiments/blend/e55_candidates.json."""
import argparse, hashlib, json, os, sys
from pathlib import Path
os.environ["E14_VARIANT"] = "natural"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import pyarrow.parquet  # noqa: F401
from e14_presentations import ROOT, load_rows, render
from e14_score import chat, cached_revision
OUT = ROOT / "data/raw/blend/e55"; CAND = ROOT / "experiments/blend/e55_candidates.json"; CAP = 20000
POOL = ["Qwen/Qwen2.5-3B-Instruct", "Qwen/Qwen3-1.7B", "HuggingFaceTB/SmolLM3-3B"]; NAMES = [m.split("/")[-1] for m in POOL]


def score(mid, keys, rows, dest):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    rev = cached_revision(mid); tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    LET = [" A", " B", " C", " D"]; ids = [tok.encode(L, add_special_tokens=False) for L in LET]; assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 4; ids = [e[0] for e in ids]
    texts = {}
    for k in keys:
        q, r, f = k.split("|"); s, u, _ = render(rows.loc[q], int(r), int(f)); texts[k] = chat(tok, s, u)
    mism = chk = 0
    for k in texts:
        base = tok(texts[k], add_special_tokens=False).input_ids
        for L, i in zip(LET, ids): chk += 1; mism += int(tok(texts[k] + L, add_special_tokens=False).input_ids != base + [i])
    assert mism == 0, f"contextual token mismatch {mid} {mism}/{chk}"
    order = sorted(texts, key=lambda k: len(texts[k])); res = {}
    with torch.no_grad():
        for s0 in range(0, len(order), 8):
            ch = order[s0:s0 + 8]; enc = tok([texts[k] for k in ch], return_tensors="pt", padding=True).to("cuda")
            lg = model(**enc, logits_to_keep=1).logits[:, -1, ids].float().cpu().numpy(); assert np.isfinite(lg).all()
            for k, v in zip(ch, lg): res[k] = v.tolist()
    assert len(res) == len(keys); dest.parent.mkdir(parents=True, exist_ok=True); dest.write_text(json.dumps(res))
    dest.with_suffix(".meta.json").write_text(json.dumps({"model": mid, "revision": rev, "n": len(res), "token_check_mismatch": mism, "checked": chk, "keys_sha256": hashlib.sha256("\n".join(sorted(res)).encode()).hexdigest()}, indent=1))
    del model; torch.cuda.empty_cache()


def correct(logits, q, r, ans):
    perm = [(j - r) % 4 for j in range(4)]; return perm[int(np.argmax(logits))] == ans[q]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--stage", type=int, required=True); a = ap.parse_args()
    s = pd.read_csv(ROOT / "experiments/blend/e55_sample.csv"); rows = load_rows(s.mcqid); ans = {r.mcqid: "ABCD".index(r.answer_idx) for r in s.itertuples()}
    if a.stage == 1:
        keys = [f"{q}|{r}|0" for q in s.mcqid for r in range(4)]; assert len(keys) * 3 <= CAP
        for mid, nm in zip(POOL, NAMES):
            d = OUT / nm / "stage1.json"
            if d.exists(): print("cached", nm); continue
            score(mid, keys, rows, d); print("done stage1", nm, flush=True)
    else:
        S1 = {nm: json.load(open(OUT / nm / "stage1.json")) for nm in NAMES}
        if CAND.exists(): cand = json.load(open(CAND))["candidates"]
        else:
            cand = []
            for q in s.mcqid:
                c4 = [sum(correct(S1[nm][f"{q}|{r}|0"], q, r, ans) for r in range(4)) for nm in NAMES]
                if sum(x == 4 for x in c4) == 1 and sum(x <= 2 for x in c4) == 2: cand.append(q)
            n_found = len(cand); room = (CAP - len(s) * 4 * 3) // 24
            if len(cand) > room:
                rng = np.random.default_rng(20261211); cand = [cand[i] for i in sorted(rng.permutation(len(cand))[:room])]
            CAND.write_text(json.dumps({"n_screen_pass": n_found, "n_scored": len(cand), "budget_candidates": room, "candidates": cand}, indent=1)); print("candidates", n_found, "scored", len(cand))
        assert len(s) * 4 * 3 + len(cand) * 24 <= CAP
        keys = [f"{q}|{r}|{f}" for q in cand for f in (1, 2) for r in range(4)]
        for mid, nm in zip(POOL, NAMES):
            d = OUT / nm / "stage2.json"
            if d.exists(): print("cached", nm); continue
            score(mid, keys, rows, d); print("done stage2", nm, flush=True)
        print("total passes", len(s) * 4 * 3 + len(cand) * 24)


if __name__ == "__main__": main()
