"""E48: score the 4 frozen models on the frozen confirmation items (reports/upgrade_v3/confirmation_protocol.md). Resumable, token-budget batching,
E24 prompt + contextual-token check. Cap 4 x 10,624 = 42,496 passes. Output experiments/results/e48/<model>.json {item_id: [logit_A..D]} + meta.
python experiments/e48_score.py [--models ...]   (default order: anchor first)"""
import argparse, glob, hashlib, json, os, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "experiments/results/e48"
MODELS = ["unsloth/Llama-3.1-8B-Instruct-bnb-4bit", "Qwen/Qwen2.5-3B-Instruct", "microsoft/Phi-4-mini-instruct", "HuggingFaceTB/SmolLM3-3B"]


def build_df():
    ids = (ROOT / "experiments/e47_confirmation_item_ids.txt").read_text().split("\n"); want = {}
    for i in ids: lang, k = i.rsplit("_", 1); want.setdefault(lang, []).append(int(k))
    parts = []
    for lang, ks in want.items():
        d = pd.read_parquet(glob.glob(str(ROOT / "data/raw/include_base_44" / lang / "test-*.parquet"))[0]).reset_index(drop=True)
        d = d.iloc[sorted(ks)].copy(); d["item_id"] = [f"{lang}_{k}" for k in sorted(ks)]; d["language"] = lang; d["cluster"] = lang + "|" + d.subject.astype(str); parts.append(d)
    df = pd.concat(parts).reset_index(drop=True)
    assert len(df) == len(ids) == 10624 and hashlib.sha256("\n".join(sorted(ids, key=ids.index)).encode()).hexdigest() == json.load(open(ROOT / "experiments/e47_frozen_config.json"))["confirmation_item_ids_sha256"]
    return df


def main():
    import pyarrow.parquet  # noqa: F401  (before torch)
    df = build_df()
    import numpy as np, torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from e24_score import prompt
    from e12_blend_score import cached_revision
    ap = argparse.ArgumentParser(); ap.add_argument("--models", nargs="+", default=MODELS); a = ap.parse_args(); OUT.mkdir(parents=True, exist_ok=True)
    for mid in a.models:
        name = mid.split("/")[-1]; f = OUT / f"{name}.json"; res = json.loads(f.read_text()) if f.exists() else {}
        if len(res) == len(df): print("cached", name); continue
        rev = cached_revision(mid); tok = AutoTokenizer.from_pretrained(mid, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
        model = AutoModelForCausalLM.from_pretrained(mid, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
        LET = [" A", " B", " C", " D"]; ids = [tok.encode(L, add_special_tokens=False) for L in LET]; assert all(len(e) == 1 for e in ids) and len({e[0] for e in ids}) == 4; ids = [e[0] for e in ids]
        texts = {r.item_id: prompt(tok, r) for _, r in df.iterrows()}
        bad = sum(int(tok(t + L, add_special_tokens=False).input_ids != tok(t, add_special_tokens=False).input_ids + [i]) for t in list(texts.values())[::25] for L, i in zip(LET, ids)); assert bad == 0, f"contextual token mismatch {name}: {bad}"
        tl = {k: min(len(tok(t, add_special_tokens=False).input_ids), 2048) for k, t in texts.items()}
        todo = sorted((k for k in texts if k not in res), key=lambda k: tl[k]); print(name, "todo", len(todo), flush=True); n = 0; s = 0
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
        assert len(res) == len(df); f.write_text(json.dumps(res))
        (OUT / f"{name}.meta.json").write_text(json.dumps({"model": mid, "revision": rev, "n": len(res), "token_check_mismatch": bad, "batching": "token budget 3000, max 8"}))
        del model; torch.cuda.empty_cache(); print("done", name, flush=True)


if __name__ == "__main__":
    main()
