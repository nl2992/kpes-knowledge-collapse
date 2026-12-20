"""E87: deployable LLM answer-equivalence grouping for the 200 BLEnD free-form items (extends E70A with a non-lexical, gold-free grouping). Llama-3.1-8B (4-bit) judges, for every pair
of normalised distinct answers to the same question, whether they are equivalent. Clusters are the connected components of 'yes' pairs. Correctness labels are the E65 human labels.
Reads the git-ignored annotation folder; writes only aggregates to experiments/e87_llm_equivalence.json. Protocol reports/upgrade_v4/e85_protocol.md (addendum)."""
import collections, json, re, sys, unicodedata
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).resolve().parent))
import e65_annotation as e65

OUT = e65.OUT; ORDER = e65.ORDER; STOP = {"a", "an", "the", "of", "and", "in", "to", "is"}
CACHE = ROOT / "experiments/results/e87/pairs.json"


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower()); s = "".join(c for c in s if not unicodedata.combining(c)); s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(w for w in s.split() if w not in STOP)


def load():
    folder = OUT / "filled"; meta = json.loads((OUT / "key.json").read_text(encoding="utf-8")); rows, items = meta["rows"], meta["items"]
    people = sorted(p for p in folder.iterdir() if p.is_dir() and p.name.startswith("annotator_"))
    ann = [{r["row_id"]: r for f in sorted(p.glob("*.csv")) for r in e65.read_csv(f)} for p in people]
    adj = {r["row_id"]: r["judgment"].strip().lower() for r in e65.read_csv(folder / "adjudicated.csv")}
    final = {i: (ann[0][i]["judgment"].strip().lower() if ann[0][i]["judgment"].strip().lower() == ann[1][i]["judgment"].strip().lower() else adj[i]) for i in rows}
    qtext = {}
    for f in (OUT / "sheets").glob("*.csv"):
        for r in e65.read_csv(f): qtext[r["row_id"].rsplit("|", 1)[0]] = r["question"]
    return rows, items, final, qtext


def judge_pairs(jobs):
    import pyarrow.parquet  # noqa: F401
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from e12_blend_score import cached_revision, DATE
    MID = "unsloth/Llama-3.1-8B-Instruct-bnb-4bit"; rev = cached_revision(MID); tok = AutoTokenizer.from_pretrained(MID, revision=rev); tok.padding_side = "left"; tok.pad_token = tok.pad_token or tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MID, revision=rev, dtype=torch.bfloat16, device_map="cuda", use_kernels=False).eval()
    yes, no = tok.encode(" Yes", add_special_tokens=False)[0], tok.encode(" No", add_special_tokens=False)[0]; res = {}
    keys = list(jobs)
    with torch.no_grad():
        for s in range(0, len(keys), 8):
            ch = keys[s:s + 8]; texts = []
            for k in ch:
                q, a, b = jobs[k]
                user = f"Question: {q}\nAnswer 1: {a}\nAnswer 2: {b}\n\nDo Answer 1 and Answer 2 give the same answer to the question (the same entity, number or meaning, ignoring wording and spelling)? Reply Yes or No."
                msgs = [{"role": "user", "content": user}]
                texts.append(re.sub(r"Today Date: \d{2} \w+ \d{4}", f"Today Date: {DATE}", tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)) + "Answer:")
            enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=1024).to("cuda")
            lg = model(**enc, logits_to_keep=1).logits[:, -1, :].float().cpu().numpy()
            for k, v in zip(ch, lg): res[k] = float(v[yes] - v[no])
    return res


def main():
    rows, items, final, qtext = load(); by_item = collections.defaultdict(list)
    for i in sorted(rows): by_item[rows[i]["item"]].append(i)
    jobs = {}
    for it in items:
        ids = by_item[it]; ans = [rows[i]["answer"] for i in ids]
        for a in range(len(ids)):
            for b in range(a + 1, len(ids)):
                if norm(ans[a]) != norm(ans[b]): jobs[f"{ids[a]}##{ids[b]}"] = (qtext[it], ans[a], ans[b])
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    sc = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    todo = {k: v for k, v in jobs.items() if k not in sc}; print("pairs", len(jobs), "todo", len(todo), flush=True)
    if todo: sc.update(judge_pairs(todo)); CACHE.write_text(json.dumps(sc))
    n = len(items); C = np.zeros((n, 5), bool); K = {}
    for thr_name, thr in (("T0", 0.0), ("T2", 2.0)):
        KL = [[None] * 5 for _ in range(n)]
        for x, it in enumerate(items):
            ids = by_item[it]; p = {i: i for i in ids}
            def f(a):
                while p[a] != a: p[a] = p[p[a]]; a = p[a]
                return a
            ans = [norm(rows[i]["answer"]) for i in ids]
            for a in range(len(ids)):
                for b in range(a + 1, len(ids)):
                    same = ans[a] == ans[b] or sc.get(f"{ids[a]}##{ids[b]}", -9) > thr
                    if same: p[f(ids[a])] = f(ids[b])
            for r, i in enumerate(ids):
                ok = final[i] == "yes"
                for m in rows[i]["models"]:
                    j = ORDER.index(m); C[x, j] = ok; KL[x][j] = ("c", f(i)) if thr_name else None
        K[thr_name] = KL
    KE = [[None] * 5 for _ in range(n)]
    for x, it in enumerate(items):
        for i in by_item[it]:
            for m in rows[i]["models"]: KE[x][ORDER.index(m)] = ans_key = rows[i]["answer"]
    KN = [[None] * 5 for _ in range(n)]
    for x, it in enumerate(items):
        for i in by_item[it]:
            for m in rows[i]["models"]: KN[x][ORDER.index(m)] = norm(rows[i]["answer"]) or i
    res = {"n_items": n, "n_pairs_judged": len(jobs)}
    for name, KL in (("exact", KE), ("normalised", KN), ("llm_T0", K["T0"]), ("llm_T2", K["T2"])):
        ok = np.zeros(n, bool)
        for x in range(n):
            votes = collections.Counter(KL[x][j] for j in range(5) if KL[x][j] is not None)
            if not votes: continue
            top = max(votes.values()); wj = next(j for j in range(5) if KL[x][j] is not None and votes[KL[x][j]] == top); mem = [j for j in range(5) if KL[x][j] == KL[x][wj]]
            ok[x] = C[x, mem[0]]
        cov = C.any(1); sup = cov & ~ok
        res[name] = {"plurality_pct": 100 * float(ok.mean()), "suppressed": int(sup.sum()), "wrong": int((~ok).sum()), "suppression_share_of_error_pct": 100 * float(sup.sum() / max((~ok).sum(), 1)),
                     "classes_per_item": float(np.mean([len({KL[x][j] for j in range(5) if KL[x][j] is not None}) for x in range(n)]))}
    oracle = np.zeros(n, bool)
    for x in range(n): oracle[x] = C[x].any()
    res["oracle_any_correct_pct"] = 100 * float(oracle.mean())
    Path(__file__).with_suffix(".json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
