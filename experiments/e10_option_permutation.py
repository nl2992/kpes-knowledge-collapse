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
    import itertools
    gold = df.answer.map("ABCD".index).to_numpy()
    names = [m.split("/")[-1] for m in MODELS]
    content = {}
    for n in names:
        content[n] = []
        for rot in range(4):
            lg = np.array([json.loads((OUT / n / f"rot{rot}.json").read_text())[str(i)] for i in df.data_idx])
            content[n].append((lg.argmax(1) - rot) % 4)   # option content chosen
    res = {"models": names, "per_model": {}, "pairs": {}}
    for n in names:
        v = np.stack(content[n], 1)
        maj = np.array([np.bincount(x, minlength=4).argmax() for x in v])
        wrong0 = content[n][0] != gold
        res["per_model"][n] = {
            "acc_rotation0": float((content[n][0] == gold).mean()),
            "acc_by_rotation": [float((c == gold).mean()) for c in content[n]],
            "acc_rotation_majority": float((maj == gold).mean()),
            "same_content_all_rotations": float((v == v[:, :1]).all(1).mean()),
            "wrong_at_rot0_same_wrong_content_later": float(np.mean([(content[n][r][wrong0] == content[n][0][wrong0]).mean() for r in (1, 2, 3)]))}
    # Shared wrong answers: pairs both wrong AND agreeing on the wrong option content in the original order.
    # Does that content persist when options are rotated (knowledge-driven), or the displayed letter (position-driven)?
    cont, lett = [], []
    for a_, b_ in itertools.combinations(names, 2):
        m = (content[a_][0] != gold) & (content[b_][0] != gold) & (content[a_][0] == content[b_][0])
        c0 = content[a_][0][m]
        cp = [float(((content[a_][r][m] == c0) & (content[b_][r][m] == c0)).mean()) for r in (1, 2, 3)]
        lp = [float((((content[a_][r][m] + r) % 4 == c0) & ((content[b_][r][m] + r) % 4 == c0)).mean()) for r in (1, 2, 3)]
        res["pairs"][f"{a_}|{b_}"] = {"n_shared_wrong_rot0": int(m.sum()), "both_repeat_content_rot1_3": cp, "both_repeat_letter_rot1_3": lp}
        cont.append(np.mean(cp)); lett.append(np.mean(lp))
    res["shared_wrong_content_persistence"] = float(np.mean(cont))
    res["shared_wrong_letter_persistence"] = float(np.mean(lett))
    res["note"] = "random reference for two models independently re-picking one specific wrong option is about 1/9 = 0.11"
    return res


if __name__ == "__main__":
    df = pd.read_csv(RAW / "CulturalBench-Easy.csv")
    for m in MODELS:
        run_model(m, df)
    res = analyse(df)
    (ROOT / "experiments" / "e10_option_permutation.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ('per_model', 'shared_wrong_content_persistence', 'shared_wrong_letter_persistence')}, indent=1))
