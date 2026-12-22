"""E90b: rerun the E90 analysis on MMLU-Pro items that do not appear in the LRB small or flagship MMLU-Pro records.
Match rule: first 80 normalised characters of the question text (see experiments/e90_lrb_overlap.json).
Builds data/processed/mmlu_pro_{Pn,Sn}_bench.npz from the E90 bench files and writes experiments/e90b_nonoverlap.json.
python experiments/e90b_nonoverlap.py"""
import glob, json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e90_analysis as A
from e90_score import load
ROOT = Path(__file__).resolve().parents[1]
norm = lambda t: re.sub(r"\W+", " ", t.lower()).strip()[:80]


def seen_keys():
    s = set()
    for sub in ("test_1000", "test_3000"):
        f = sorted(glob.glob(str(ROOT / f"data/raw/llmrouterbench/extract/bench-release/mmlupro/{sub}/*/*.json")))[0]
        s |= {norm(r["origin_query"]) for r in json.load(open(f, encoding="utf-8"))["records"]}
    return s


def main():
    df = load(); seen = seen_keys(); fresh = np.array([norm(q) not in seen for q in df.question]); derived = df.src.str.startswith("ori_mmlu").values
    z = np.load(ROOT / "data/processed/mmlu_pro_all_bench.npz", allow_pickle=True)
    for tag, m in (("Pn", fresh & ~derived), ("Sn", fresh & derived)):
        np.savez_compressed(ROOT / f"data/processed/mmlu_pro_{tag}_bench.npz", E=z["E"][m], codes=z["codes"][m], gold=z["gold"][m], g=z["g"][m], group_names=z["group_names"], models=z["models"], invalid=-1)
        print(tag, int(m.sum()))
    A.SETS = {"Pn": "mmlu_pro_Pn", "Sn": "mmlu_pro_Sn"}
    out = ROOT / "experiments/e90b_nonoverlap.json"; A.HERE = out.parent; real = open

    class Redirect:
        def __init__(self, f): self.f = f

    A.json = type("J", (), {"dumps": staticmethod(json.dumps), "loads": staticmethod(json.loads), "dump": staticmethod(lambda o, fp, **kw: json.dump(o, fp, **kw))})
    import builtins
    builtins_open = builtins.open
    builtins.open = lambda f, *a, **k: builtins_open(out if str(f).endswith("e90_analysis.json") else f, *a, **k)
    try: A.main()
    finally: builtins.open = builtins_open


if __name__ == "__main__":
    main()
