"""E96 (protocol step P4): build the untouched confirmatory item set for method v1. No model is run and no accuracy is computed.
Sources (test splits, pinned in data/raw/method_v1/revisions.json): TUMLU-mini (Turkic languages except Turkish), KMMLU, GreekMMLU, EusExams (eu), IndoCareer.
Filters: exactly four non-empty options and one valid answer, no duplicate within the set or against any local INCLUDE file (normalised question, or question plus options),
prompt of at most 1,024 Gemma-2 tokens. Fixed per-source caps drawn by SHA-256 order (KMMLU, Greek, Basque 2,500 each, IndoCareer 1,000, TUMLU all).
Writes data/raw/method_v1/items.parquet (not committed: licences) and experiments/method_v1_items.json (IDs, counts, removals, SHA-256)."""
import glob, hashlib, json, re, sys, unicodedata
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; RAW = ROOT / "data/raw/method_v1"
CAPS = {"kmmlu": 2500, "greek": 2500, "eus": 2500, "indo": 1000, "tumlu": None}


def norm(t):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", str(t)).casefold())


def rows():
    out = []
    def add(src, lang, subject, i, q, opts, ans):
        out.append({"source": src, "language": lang, "subject": str(subject), "item_id": f"{src}|{lang}|{subject}|{i}", "question": q, "options": opts, "answer": ans})
    for f in sorted(glob.glob(str(RAW / "tumlu/*/test*.parquet"))):
        lang = Path(f).parent.name
        if lang == "turkish": continue   # protocol exclusion: possible overlap with TurkishMMLU, which INCLUDE reuses
        d = pd.read_parquet(f)
        for i, r in enumerate(d.itertuples()):
            add("tumlu", lang, r.subject, i, r.question, list(r.choices), "ABCD".find(str(r.answer).strip()) if len(str(r.answer).strip()) == 1 else -1)
    for f in sorted(glob.glob(str(RAW / "kmmlu/data/*-test.csv"))):
        sub = Path(f).name[:-9]; d = pd.read_csv(f)
        for i, r in d.iterrows(): add("kmmlu", "korean", sub, i, r["question"], [r["A"], r["B"], r["C"], r["D"]], int(r["answer"]) - 1)
    for f in sorted(glob.glob(str(RAW / "greek/*/test*.parquet"))):
        sub = Path(f).parent.name
        if sub == "All": continue
        d = pd.read_parquet(f)
        for i, r in enumerate(d.itertuples()): add("greek", "greek", sub, i, r.question, list(r.choices), int(r.answer))
    for f in sorted(glob.glob(str(RAW / "eus/data/eu/**/*.jsonl"), recursive=True)):
        sub = Path(f).stem
        for i, line in enumerate(open(f, encoding="utf-8")):
            r = json.loads(line); a = r.get("answer")
            add("eus", "basque", sub, i, r["question"], list(r["candidates"]), int(a) if a is not None and a == a else -1)
    for f in sorted(glob.glob(str(RAW / "indo/*/test.csv"))):
        sub = Path(f).parent.name; d = pd.read_csv(f)
        for i, r in d.iterrows():
            opts = [r[f"Option {L}"] for L in "ABCDE" if f"Option {L}" in d.columns and isinstance(r[f"Option {L}"], str) and r[f"Option {L}"].strip() not in ("", "-")]
            add("indo", "indonesian", sub, i, r["Question"], opts, "ABCD".find(str(r["Answer Key"]).strip().upper()) if len(str(r["Answer Key"]).strip()) == 1 else -1)
    return out


def seen_include():
    q, full, files = set(), set(), 0
    for f in glob.glob(str(ROOT / "data/raw/include*/**/*.parquet"), recursive=True) + glob.glob(str(ROOT / "experiments/blend/*sample*.parquet")):
        d = pd.read_parquet(f)
        if "question" not in d.columns: continue
        files += 1
        for r in d.to_dict("records"):
            n = norm(r["question"]); q.add(n)
            full.add(n + "".join(sorted(norm(r.get("option_" + L, "")) for L in "abcd")))
    return q, full, files


def main():
    from transformers import AutoTokenizer
    sys.path.insert(0, str(ROOT / "experiments")); sys.path.insert(0, str(ROOT / "src"))
    from e12_blend_score import cached_revision
    mid = "unsloth/gemma-2-9b-it-bnb-4bit"; tok = AutoTokenizer.from_pretrained(mid, revision=cached_revision(mid))
    q_seen, full_seen, files = seen_include(); assert files > 0 and len(q_seen) > 1000, (files, len(q_seen))
    rem, seen, keep = {}, set(), []
    bump = lambda s, k: rem.setdefault(s, {}).__setitem__(k, rem.setdefault(s, {}).get(k, 0) + 1)
    allrows = sorted(rows(), key=lambda r: hashlib.sha256(r["item_id"].encode()).hexdigest())
    for r in allrows:
        s = r["source"]; opts = [str(o).strip() for o in r["options"]]
        if len(opts) != 4 or any(o in ("", "nan") for o in opts) or len({norm(o) for o in opts}) != 4: bump(s, "not_four_distinct_options"); continue
        if r["answer"] not in (0, 1, 2, 3) or not norm(r["question"]): bump(s, "bad_answer_or_question"); continue
        n = norm(r["question"]); key = n + "".join(sorted(norm(o) for o in opts))
        if n in q_seen or key in full_seen: bump(s, "in_local_include"); continue
        if key in seen: bump(s, "duplicate_within_set"); continue
        if len(tok(str(r["question"]) + "\n" + "\n".join(opts)).input_ids) > 940: bump(s, "too_long"); continue   # leaves room for the chat template under 1,024
        seen.add(key)
        if CAPS[s] is not None and sum(k["source"] == s for k in keep) >= CAPS[s]: bump(s, "over_cap"); continue
        keep.append({**r, "options": opts})
    keep.sort(key=lambda r: r["item_id"])
    df = pd.DataFrame(keep)
    for j, L in enumerate("abcd"): df["option_" + L] = [o[j] for o in df.options]
    df = df.drop(columns="options"); df.to_parquet(RAW / "items.parquet", index=False)
    ids = list(df.item_id); assert len(set(ids)) == len(ids)
    text = "\n".join(f"{r.item_id}\t{r.question}\t{r.option_a}\t{r.option_b}\t{r.option_c}\t{r.option_d}\t{r.answer}" for r in df.itertuples())
    out = {"n": len(df), "by_source": df.source.value_counts().to_dict(), "by_language": df.language.value_counts().to_dict(), "removed": rem, "include_files_checked": files,
           "answer_position_counts": df.answer.value_counts().sort_index().tolist(), "content_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
           "revisions": json.load(open(RAW / "revisions.json")), "item_ids": ids}
    json.dump(out, open(ROOT / "experiments/method_v1_items.json", "w"), indent=1)
    print(json.dumps({k: out[k] for k in out if k not in ("item_ids", "revisions")}, indent=1))


if __name__ == "__main__":
    main()
