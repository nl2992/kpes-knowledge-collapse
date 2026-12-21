"""E90: build Bench npz files (all, P = non-MMLU-derived, S = MMLU-derived) from experiments/results/e90/*.json. Protocol reports/upgrade_v4/e90_protocol.md.
python experiments/e90_build_bench.py [--allow-partial]"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e90_score import load, MODELS
ROOT = Path(__file__).resolve().parents[1]; RES = ROOT / "experiments/results/e90"


def main():
    df = load(); names = [m.split("/")[-1] for m in MODELS]
    have = [n for n in names if (RES / f"{n}.json").exists() and len(json.loads((RES / f"{n}.json").read_text())) == len(df)]
    if len(have) < len(names) and "--allow-partial" not in sys.argv: raise SystemExit(f"incomplete models {sorted(set(names) - set(have))}")
    gold = df.answer_index.values.astype(np.int8); codes = np.zeros((len(df), len(have)), np.int8)
    for j, n in enumerate(have):
        r = json.loads((RES / f"{n}.json").read_text()); codes[:, j] = [int(np.argmax(r[str(q)])) for q in df.question_id]
    E = (codes != gold[:, None]).astype(np.int8)
    cats, g = np.unique(df.category.values, return_inverse=True); derived = df.src.str.startswith("ori_mmlu").values
    out = ROOT / "data/processed"; out.mkdir(parents=True, exist_ok=True)
    for tag, m in [("all", np.ones(len(df), bool)), ("P", ~derived), ("S", derived)]:
        np.savez_compressed(out / f"mmlu_pro_{tag}_bench.npz", E=E[m], codes=codes[m], gold=gold[m], g=g[m], group_names=cats, models=np.array(have), invalid=-1)
        print(tag, int(m.sum()), "accuracy per model", np.round(1 - E[m].mean(0), 3).tolist(), "oracle coverage", float((E[m] == 0).any(1).mean()))
    print("models", have)


if __name__ == "__main__":
    main()
