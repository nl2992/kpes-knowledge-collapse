"""E58 shared: MMLU-Redux ('ok' items only) loading, sample draw, prompt rendering (generic wording; same three formulations as E14)."""
import glob, hashlib, json
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.ipc as ipc
ROOT = Path(__file__).resolve().parents[1]; SEED, N = 20261212, 1400
SAMPLE = ROOT / "experiments/mmlu/e58_sample.csv"
SYS0 = "Answer the multiple-choice question with a single letter: A, B, C or D."
SYS1 = "Pick the option that correctly answers the question. Reply with one letter: A, B, C or D."
def load_all():
    out = []
    for d in sorted(glob.glob(str(ROOT / "data/raw/mmlu_redux/*/"))):
        f = glob.glob(d + "/*.arrow")
        if not f: continue
        try: t = ipc.open_stream(f[0]).read_all()
        except Exception: t = ipc.open_file(f[0]).read_all()
        df = t.to_pandas(); df["subject"] = Path(d).name; df["row"] = range(len(df)); out.append(df)
    df = pd.concat(out, ignore_index=True); df["qid"] = df.subject + ":" + df.row.astype(str)
    df = df[(df.error_type == "ok") & (df.choices.map(len) == 4)].copy(); df["choices"] = df.choices.map(list); return df
def build_sample():
    df = load_all().sort_values("qid"); idx = np.random.default_rng(SEED).permutation(len(df))[:N]
    s = df.iloc[sorted(idx)].reset_index(drop=True); s["answer_idx"] = s.answer.map(lambda a: "ABCD"[int(a)]); s["template"] = s.subject; return s
def load_rows(qids):
    df = load_all().set_index("qid"); return df.loc[list(qids)]
def render(row, r, f):
    stem = row.question.strip(); orig = list(row.choices); perm = [(j - r) % 4 for j in range(4)]; shown = [orig[p] for p in perm]
    if f == 0: return SYS0, stem + "\n" + "\n".join(f"{'ABCD'[j]}. {shown[j]}" for j in range(4)), perm
    if f == 1: return SYS1, "Question: " + stem + "\nOptions:\n" + "\n".join(f"{'ABCD'[j]}. {shown[j]}" for j in range(4)), perm
    return None, stem + "\n" + "\n".join(f"({'ABCD'[j]}) {shown[j]}" for j in range(4)) + "\nChoose the correct option and answer with its letter.", perm
if __name__ == "__main__":
    s = build_sample(); SAMPLE.parent.mkdir(exist_ok=True); s[["qid", "subject", "template", "answer_idx", "question"]].to_csv(SAMPLE, index=False)
    print(len(s), s.subject.nunique(), s.answer_idx.value_counts().to_dict(), hashlib.sha256("\n".join(s.qid).encode()).hexdigest())
