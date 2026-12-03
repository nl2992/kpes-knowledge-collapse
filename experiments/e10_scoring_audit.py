"""P0 scoring audit.
A. Candidate restriction: for every aggregator, how often is its prediction NOT a valid answer given by a
   selected member, and how often would that out-of-candidate answer equal the known gold (a correct answer the
   shared scorer cannot credit)?
B. Same-string conflicts: within a question, identical answer code with different member correctness.
   Effect on top-8 plurality accuracy under three correctness rules for the winning string:
   representative (shared scorer), any member with that string correct, all members with that string correct.
Seed 0 split, k in {5, 8}, selectors top-k accuracy and greedy coverage, test questions only.
"""
import json
from pathlib import Path
import numpy as np
from kpes.protocol import grouped_split, load_bench, vote_correct, answer_correct
from kpes.select import baselines as bl
from kpes.aggregate import all_aggregators, correct_of

HERE = Path(__file__).resolve().parent
out = {"A": {}, "B": {}}
for bench in ("helm_mmlu", "llmrouterbench", "llmrouterbench_flagship", "culturalbench"):
    b = load_bench(bench)
    ci, ti = grouped_split(b, 0); bc, bt = b.subset(ci), b.subset(ti); c = bl.Cal(bc)
    out["A"][bench] = {}
    for k in (5, 8):
        if k > len(b.models): continue
        for sname, sel in (("topk", lambda: bl.topk_accuracy(c, k)), ("greedy_cov", lambda: bl.greedy_coverage(c, k))):
            S = list(sel())
            valid = (bt.codes[:, S] >= 0)
            if bt.invalid >= 0: valid &= bt.codes[:, S] != bt.invalid
            for agg in all_aggregators():
                pred = np.asarray(agg.fit(bc, S).predict(bt))
                member = (bt.codes[:, S] == pred[:, None]) & valid
                novel = ~member.any(1)
                has_gold = bt.gold >= 0
                eq_gold = novel & has_gold & (pred == bt.gold)
                key = f"{sname}|k{k}|{agg.name}"
                out["A"][bench][key] = {"novel_rate": float(novel.mean()), "novel_equals_gold": float(eq_gold.mean()),
                                        "all_members_invalid": float((~valid.any(1)).mean())}
    # B: conflicts and effect (top-8 / top-5 by accuracy on calibration, evaluated on test)
    for k in (5, 8):
        if k > len(b.models): continue
        S = list(bl.topk_accuracy(c, k)); acc = c.acc
        sub = bt.codes[:, S]; E = bt.E[:, S]
        n_multi = n_conf = 0
        for i in range(bt.n):
            for v in set(sub[i][sub[i] >= 0]):
                m = sub[i] == v
                if m.sum() > 1:
                    n_multi += 1; n_conf += int(E[i, m].min() != E[i, m].max())
        # plurality winner under shared scorer; alternative correctness for the winning string
        Sr = sorted(S, key=lambda m: -acc[m])
        from kpes.protocol import vote_correct
        base = vote_correct(bt, Sr, acc)
        C = max(int(bt.codes[:, Sr].max()) + 1, 5)
        score = np.zeros((bt.n, C + 1)); rows = np.arange(bt.n)
        for r, m in enumerate(Sr):
            col = np.where(bt.codes[:, m] < 0, C, bt.codes[:, m]); score[rows, col] += 1.0 + 0.5 ** (r + 1) / 2
        score[:, C] = -np.inf
        if bt.invalid >= 0: score[:, bt.invalid] = -np.inf
        pred = score.argmax(1)
        anyc = np.zeros(bt.n); allc = np.zeros(bt.n)
        for i in range(bt.n):
            m = (bt.codes[i, Sr] == pred[i]) & (pred[i] >= 0)
            if m.any():
                e = bt.E[i, Sr][m]; anyc[i] = float((e == 0).any()); allc[i] = float((e == 0).all())
        out["B"][f"{bench}|k{k}"] = {"strings_with_multiple_members": n_multi, "conflicting": n_conf,
                                      "conflict_rate": n_conf / max(1, n_multi),
                                      "plurality_acc_representative": float(base.mean()),
                                      "plurality_acc_any_correct": float(anyc.mean()), "plurality_acc_all_correct": float(allc.mean())}
        r = out["B"][f"{bench}|k{k}"]
        print(f"B {bench:24s} k={k} multi={n_multi:6d} conflicts={n_conf:5d} ({100*r['conflict_rate']:.2f}%) acc rep {r['plurality_acc_representative']:.4f} any {r['plurality_acc_any_correct']:.4f} all {r['plurality_acc_all_correct']:.4f}", flush=True)
    worst = sorted(((v["novel_rate"], k) for k, v in out["A"][bench].items()), reverse=True)[:6]
    print("A", bench, "highest novel-rate:", [(f"{r:.3f}", k) for r, k in worst], flush=True)
(HERE / "e10_scoring_audit.json").write_text(json.dumps(out, indent=1))
