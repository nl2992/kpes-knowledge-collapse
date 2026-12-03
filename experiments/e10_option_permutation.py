"""Option-order permutation check for the CulturalBench position-bias concern (reports/cultural_protocol_audit.md).

Each cached open model scores every CulturalBench-Easy question under the 4 cyclic rotations of the options
(option content i is shown at letter (i + r) mod 4), same prompt and next-token-letter scoring as
e07_culturalbench_local.py. Test: among pairs of models that are both wrong on a question, how often do they
pick the same *displayed letter* vs the same *option content*? A shared wrong answer driven by knowledge should
keep content agreement across rotations; one driven by position preference keeps letter agreement and loses
content agreement (chance for two wrong picks among the 3 wrong options is 1/3).

Needs torch + CUDA (run with an environment that has them, outside the project env).
Usage: python experiments/e10_option_permutation.py
Output: data/raw/culturalbench/responses/permuted/<model>/rot<r>.json ({data_idx: [logit_A..logit_D]} by displayed letter)
        and experiments/e10_option_permutation.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "culturalbench"
OUT = RAW / "responses" / "permuted"
MODELS = ["Qwen/Qwen2.5-1.5B-Instruct", "Qwen/Qwen2.5-3B-Instruct", "Qwen/Qwen3-1.7B", "microsoft/Phi-4-mini-instruct"]
SYSTEM = "Answer the multiple-choice question about cultural knowledge with a single letter: A, B, C or D."


def prompt(tok, q, opts):
    text = q + "\n" + "\n".join(f"{L}. {o}" for L, o in zip("ABCD", opts))
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]
    try:
        t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except Exception:
        t = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    return t + "Answer: "


def run_model(mid, df):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    name = mid.split("/")[-1]
    todo = [r for r in range(4) if not (OUT / name / f"rot{r}.json").exists()]
    if not todo:
        return
    tok = AutoTokenizer.from_pretrained(mid); tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(mid, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    ids = [tok.encode(L, add_special_tokens=False)[-1] for L in "ABCD"]
    rows = list(df.itertuples())
    contents = [[r.prompt_option_a, r.prompt_option_b, r.prompt_option_c, r.prompt_option_d] for r in rows]
    for rot in todo:
        res = {}
        with torch.no_grad():
            for s in range(0, len(rows), 8):
                chunk = rows[s:s + 8]
                # displayed letter j shows content (j - rot) mod 4
                texts = [prompt(tok, r.prompt_question, [contents[s + t][(j - rot) % 4] for j in range(4)]) for t, r in enumerate(chunk)]
                enc = tok(texts, return_tensors="pt", padding=True).to("cuda")
                lg = model(**enc).logits[:, -1, ids].float().cpu().numpy()
                for r, v in zip(chunk, lg):
                    res[int(r.data_idx)] = v.tolist()
        (OUT / name).mkdir(parents=True, exist_ok=True)
        (OUT / name / f"rot{rot}.json").write_text(json.dumps(res))
        print(name, "rot", rot, "done", flush=True)
    del model
    torch.cuda.empty_cache()


def analyse(df):
    gold = df.answer.map("ABCD".index).to_numpy()
    names = [m.split("/")[-1] for m in MODELS]
    # shown[name][rot]: displayed letter chosen; content = (letter - rot) % 4
    shown, content = {}, {}
    for n in names:
        shown[n], content[n] = [], []
        for rot in range(4):
            lg = np.array([json.loads((OUT / n / f"rot{rot}.json").read_text())[str(i)] for i in df.data_idx])
            L = lg.argmax(1); shown[n].append(L); content[n].append((L - rot) % 4)
    res = {"models": names, "per_model": {}, "pairs": {}}
    for n in names:
        acc = [float((content[n][r] == gold).mean()) for r in range(4)]
        letter_share = [np.round(np.bincount(shown[n][r], minlength=4) / len(df), 3).tolist() for r in range(4)]
        # content-level debiased answer: majority of the 4 rotations (ties -> rotation 0)
        votes = np.stack(content[n], 1)
        maj = np.array([np.bincount(v, minlength=4).argmax() for v in votes])
        res["per_model"][n] = {"acc_by_rotation": acc, "acc_rotation_majority": float((maj == gold).mean()),
                               "letter_share_by_rotation": letter_share,
                               "same_content_all_rotations": float((votes == votes[:, :1]).all(1).mean())}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            row = {}
            for r in range(4):
                both = (content[a][r] != gold) & (content[b][r] != gold)
                row[f"rot{r}"] = {"n_both_wrong": int(both.sum()),
                                  "same_letter": float((shown[a][r][both] == shown[b][r][both]).mean()),
                                  "same_content": float((content[a][r][both] == content[b][r][both]).mean())}
            res["pairs"][f"{a}|{b}"] = row
    mean = {k: float(np.mean([p[f"rot{r}"][k] for p in res["pairs"].values() for r in range(4)])) for k in ("same_letter", "same_content")}
    res["pair_means_over_rotations"] = {f"rot{r}": {k: float(np.mean([p[f"rot{r}"][k] for p in res["pairs"].values()])) for k in ("same_letter", "same_content")} for r in range(4)}
    res["pair_means_all"] = mean
    return res


if __name__ == "__main__":
    df = pd.read_csv(RAW / "CulturalBench-Easy.csv")
    for m in MODELS:
        run_model(m, df)
    res = analyse(df)
    (ROOT / "experiments" / "e10_option_permutation.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"per_model": {k: {"acc": [round(x, 3) for x in v["acc_by_rotation"]], "maj": round(v["acc_rotation_majority"], 3)} for k, v in res["per_model"].items()},
                      "pair_means": res["pair_means_over_rotations"]}, indent=1))
