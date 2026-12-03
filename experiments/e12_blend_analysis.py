"""BLEnD confirmation study: analysis (protocol: reports/blend_preregistration.md + Addendum 1).

  python experiments/e12_blend_analysis.py --mode calibration   # dry run on calibration items only (2-fold by template)
  python experiments/e12_blend_analysis.py --mode test [--variant primary|alt]   # run unchanged after test logits exist

Selectors, aggregators, exclusion and matching are fit on calibration items only. Evaluation unit: item, clustered by
template; one Poisson(1) weight per template per replicate, 2,000 replicates, percentile 95% intervals. Country rates are
recomputed from weighted counts in every replicate, then the 16 country rates are averaged with equal weight (macro).
The calibration dry run exercises exactly the same code on held-out template halves of the calibration items and is not a result.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).parent))
from e12_blend_score import BLEND, MODELS, OUT  # noqa: E402
from kpes.aggregate import AccuracyWeighted, GroupCompetence, GroupRouting, Plurality, Stacked, check_candidates, correct_of  # noqa: E402
from kpes.protocol import Bench  # noqa: E402
from kpes.select.baselines import Cal, best_single, greedy_coverage, pairwise_diverse, topk_accuracy  # noqa: E402

B_REPS, BOOT_SEED, EXCLUDE_BELOW, SPREAD, MIN_FAMILIES, MIN_MATCHED = 2000, 20261204, 0.35, 0.10, 3, 4
FAMILY = {"Qwen2.5-1.5B-Instruct": "qwen", "Qwen2.5-3B-Instruct": "qwen", "Qwen3-1.7B": "qwen", "Phi-4-mini-instruct": "microsoft",
          "SmolLM2-1.7B-Instruct": "hf", "OLMo-2-0425-1B-Instruct": "ai2", "granite-3.3-2b-instruct": "ibm", "Falcon3-3B-Instruct": "tii", "SmolLM3-3B": "hf"}
SELECTORS = {"topk_acc": topk_accuracy, "greedy_cov": greedy_coverage, "pairwise_div": pairwise_diverse}


# ---------------------------------------------------------------- data
def load_bench(split: str, variant: str, models: list[str]):
    man = pd.read_csv(ROOT / "experiments" / "blend" / "manifest.csv")
    man = man[man.split == split]
    idc, gc = ("mcqid", "answer_idx") if variant == "primary" else ("mcqid_alt", "answer_idx_alt")
    man = man[man[idc].notna()].sort_values(idc).reset_index(drop=True)
    resp = {m: json.load(open(OUT / m / f"{split}_{variant}.json")) for m in models}
    L = np.stack([np.array([resp[m][q] for q in man[idc]]) for m in models], 1)       # (n, M, 4)
    codes = L.argmax(2).astype(np.int8)
    gold = man[gc].map(dict(A=0, B=1, C=2, D=3)).to_numpy().astype(np.int8)
    P = np.exp(L - L.max(2, keepdims=True)); P /= P.sum(2, keepdims=True)
    countries = sorted(man.country.unique())
    g = man.country.map({c: i for i, c in enumerate(countries)}).to_numpy()
    b = Bench(E=(codes != gold[:, None]).astype(np.int8), codes=codes, gold=gold, g=g, group_names=countries, models=models, invalid=-1)
    mc = pd.concat([pd.read_csv(BLEND / f"mc_questions_file-{i}.csv", usecols=["MCQID", "choices", "choice_countries", "answer_idx"]) for i in (1, 2)])
    mc = mc.drop_duplicates("MCQID").set_index("MCQID").loc[man[idc]]
    man["tags"] = [json.loads(s) for s in mc.choice_countries]
    man["gold_text"] = [json.loads(c)[a] for c, a in zip(mc.choices, mc.answer_idx)]
    man["p_correct"] = list(P[np.arange(len(man))[:, None], np.arange(len(models))[None, :], gold[:, None]])
    return b, man


def sub(b: Bench, idx):
    return b.subset(np.asarray(idx))


# ---------------------------------------------------------------- calibration-only rules
def calibration_rules(cal: Bench):
    acc = 1 - cal.E.mean(0)
    keep = [i for i in range(len(cal.models)) if acc[i] >= EXCLUDE_BELOW]
    names = [cal.models[i] for i in keep]
    best = None
    for r in range(len(keep), MIN_MATCHED - 1, -1):                       # largest first
        cands = []
        for comb in itertools.combinations(keep, r):
            sp = max(acc[list(comb)]) - min(acc[list(comb)])
            if sp <= SPREAD and len({FAMILY[cal.models[i]] for i in comb}) >= MIN_FAMILIES:
                cands.append((sp, [cal.models[i] for i in comb], comb))
        if cands:
            best = min(cands, key=lambda t: (t[0], t[1]))
            break
    fam = {}
    for i in sorted(keep, key=lambda i: (-acc[i], cal.models[i])):
        fam.setdefault(FAMILY[cal.models[i]], i)
    return dict(acc={cal.models[i]: float(acc[i]) for i in range(len(cal.models))}, kept=keep, excluded=[m for m in cal.models if m not in names],
                primary_k=5 if len(keep) >= 8 else 3, matched=None if best is None else dict(spread=float(best[0]), models=best[1], idx=list(best[2])),
                family_pool=sorted(fam.values()))


def aggregators():
    return {"plurality": Plurality, "acc_weighted": AccuracyWeighted, "country_competence": lambda: GroupCompetence("group"),
            "stacked": Stacked, "country_router": GroupRouting}


def pick_aggregator(cal: Bench, S, tmpl, folds=5, seed=7):
    """Highest 5-fold (template-grouped) calibration accuracy among the non-oracle aggregators; ties -> listed order."""
    ut = np.unique(tmpl)
    rng = np.random.default_rng(seed)
    fold_of = dict(zip(ut, rng.permutation(len(ut)) % folds))
    f = np.array([fold_of[t] for t in tmpl])
    out = {}
    for name in ("plurality", "acc_weighted", "country_competence", "stacked"):
        correct = np.zeros(cal.n)
        for k in range(folds):
            tr, te = np.flatnonzero(f != k), np.flatnonzero(f == k)
            a = aggregators()[name]().fit(sub(cal, tr), S)
            ev = sub(cal, te)
            correct[te] = correct_of(ev, a.predict(ev), S, a.acc)
        out[name] = float(correct.mean())
    return max(out, key=lambda n: (out[n], -list(out).index(n))), out


# ---------------------------------------------------------------- one fit/evaluate pass -> per-item vectors
def run_pass(cal: Bench, ev: Bench, cal_tmpl):
    rules = calibration_rules(cal)
    kept = rules["kept"]
    # work on the kept models only: re-index
    def restrict(b):
        return Bench(b.E[:, kept], b.codes[:, kept], b.gold, b.g, b.group_names, [b.models[i] for i in kept], b.invalid)
    cal_k, ev_k = restrict(cal), restrict(ev)
    ck = Cal(cal_k)
    k0 = rules["primary_k"]
    sets = {}
    for ks in sorted({k0, 3}):
        for sn, f in SELECTORS.items():
            sets[f"{sn}@k{ks}"] = f(ck, min(ks, len(kept)))
    sets["best_single"] = best_single(ck)
    fam = [kept.index(i) for i in rules["family_pool"]]
    kf = min(k0, len(fam))
    cf = Cal(Bench(cal_k.E[:, fam], cal_k.codes[:, fam], cal_k.gold, cal_k.g, cal_k.group_names, [cal_k.models[i] for i in fam], -1))
    for sn in ("topk_acc", "greedy_cov"):
        sets[f"family_{sn}@k{kf}"] = sorted(fam[i] for i in SELECTORS[sn](cf, kf))
    if rules["matched"]:
        mi = [kept.index(i) for i in rules["matched"]["idx"]]
        cm = Cal(Bench(cal_k.E[:, mi], cal_k.codes[:, mi], cal_k.gold, cal_k.g, cal_k.group_names, [cal_k.models[i] for i in mi], -1))
        for sn in ("topk_acc", "greedy_cov"):
            sets[f"matched_{sn}@k3"] = sorted(mi[i] for i in SELECTORS[sn](cm, 3))
    vec, info = {}, {}
    for key, S in sets.items():
        cov = (ev_k.E[:, S] == 0).any(1).astype(float)
        sel = pick_aggregator(cal_k, S, cal_tmpl)[0] if "@k" in key else "plurality"
        for an, mk in aggregators().items():
            a = mk().fit(cal_k, S)
            pred = a.predict(ev_k)
            check_candidates(ev_k, S, pred)
            vec[(key, an)] = correct_of(ev_k, pred, S, a.acc)
        vec[(key, "cov")] = cov
        info[key] = dict(models=[ev_k.models[i] for i in S], selected_aggregator=sel)
    return rules, vec, info, ev_k


# ---------------------------------------------------------------- weighted stats and bootstrap
class Boot:
    def __init__(self, g, G, tmpl, reps=B_REPS, seed=BOOT_SEED):
        ut, ti = np.unique(tmpl, return_inverse=True)
        rng = np.random.default_rng(seed)
        self.W = rng.poisson(1.0, (reps, len(ut))).astype(np.float32)[:, ti]       # (B, n)
        self.H = np.eye(G, dtype=np.float32)[g]                                      # (n, G)
        self.den = self.W @ self.H                                                    # (B, G)
        self.n_g = self.H.sum(0)

    def rates(self, v):
        v = np.asarray(v, dtype=np.float32)
        point = (v @ self.H) / self.n_g
        return point, (self.W * v) @ self.H / np.maximum(self.den, 1e-9)

    def stat(self, rates, kind):
        r = np.sort(rates, -1)
        return {"macro": rates.mean(-1), "worst": r[..., 0], "lq": r[..., :4].mean(-1)}[kind]

    def ci(self, va, vb=None, kind="macro"):
        pa, ba = self.rates(va)
        if vb is not None:
            pb, bb = self.rates(vb)
            pa, ba = pa - pb, ba - bb
            if kind != "macro":                                                       # difference of statistics, not statistic of differences
                pa0, ba0 = self.rates(va); pb0, bb0 = self.rates(vb)
                return self._pack(self.stat(pa0, kind) - self.stat(pb0, kind), self.stat(ba0, kind) - self.stat(bb0, kind))
        return self._pack(self.stat(pa, kind), self.stat(ba, kind))

    @staticmethod
    def _pack(p, b):
        lo, hi = np.percentile(b, [2.5, 97.5])
        return dict(est=float(p), lo=float(lo), hi=float(hi))


def decomposition(cov, acc, boot):
    return dict(unavailable=boot.ci(1 - cov), suppressed=boot.ci(cov - acc))


def mechanism(man: pd.DataFrame, ev: Bench, S, key_vec, boot, plur):
    """Whose answer won on suppressed items (plurality): US/UK-tagged vs other vs dummy, against the uniform-distractor share."""
    cov = (ev.E[:, S] == 0).any(1)
    supp = np.flatnonzero(cov & (plur == 0))
    from collections import Counter
    # winning code per item = plurality answer: recompute from members' codes
    res = Counter(); exp = []; obs = []; ctry = []
    for i in supp:
        votes = Counter(int(ev.codes[i, m]) for m in S)
        top = max(votes.items(), key=lambda kv: (kv[1], -kv[0]))[0]
        tags = man.tags.iloc[i]; wrong = [t for l, t in tags.items() if "ABCD".index(l) != int(ev.gold[i])]
        tag = tags["ABCD"[top]]
        if tag == "dummy":
            res["dummy"] += 1; continue
        res["US_UK" if tag in ("US", "UK") else "other"] += 1
        obs.append(tag in ("US", "UK")); exp.append(np.mean([t in ("US", "UK") for t in wrong])); ctry.append(ev.g[i])
    out = dict(n_suppressed=int(len(supp)), counts=dict(res))
    if obs:
        ctry = np.array(ctry)
        mo = np.mean([np.mean(np.array(obs)[ctry == c]) for c in np.unique(ctry)])
        me = np.mean([np.mean(np.array(exp)[ctry == c]) for c in np.unique(ctry)])
        out.update(us_uk_observed_macro=float(mo), us_uk_uniform_benchmark_macro=float(me))
    return out


def repeatability(man: pd.DataFrame, ev: Bench, S):
    P = np.stack(man.p_correct.to_list())[:, S]            # P(gold) per member, softmax over the four letter logits
    right = (ev.E[:, S] == 0)
    single = right.sum(1) == 1
    pc = np.where(right, P, 0).sum(1)
    other_max = np.where(right, -1, P).max(1)
    stable = single & (pc >= 0.8) & (other_max <= 0.2)
    low = single & (pc < 0.5)
    return dict(singleton_correct_items=int(single.sum()), high_confidence_singleton=int(stable.sum()), low_probability_singleton=int(low.sum()))


# ---------------------------------------------------------------- driver
def contrasts(vec, info, boot, k0):
    out = {}
    pairs = [("greedy_cov", "topk_acc", f"k{k0}"), ("greedy_cov", "topk_acc", "k3"), ("greedy_cov", "pairwise_div", f"k{k0}")]
    for fam in ("", "family_", "matched_"):
        pairs += [(fam + "greedy_cov", fam + "topk_acc", None)]
    for a, b, k in pairs:
        ka = [x for x in {key for key, _ in vec} if x.startswith(a + "@") and (k is None or x.endswith("@" + k))]
        kb = [x for x in {key for key, _ in vec} if x.startswith(b + "@") and (k is None or x.endswith("@" + k))]
        for xa, xb in itertools.product(sorted(ka), sorted(kb)):
            if xa.split("@")[1] != xb.split("@")[1] and not (xa.startswith("family") or xa.startswith("matched")):
                continue
            if xa.split("@")[1] != xb.split("@")[1]:
                continue
            out[f"{xa} - {xb}"] = dict(delta_coverage=boot.ci(vec[(xa, "cov")], vec[(xb, "cov")]),
                                       delta_plurality=boot.ci(vec[(xa, "plurality")], vec[(xb, "plurality")]),
                                       delta_cov_worst=boot.ci(vec[(xa, "cov")], vec[(xb, "cov")], "worst"),
                                       delta_plur_worst=boot.ci(vec[(xa, "plurality")], vec[(xb, "plurality")], "worst"),
                                       delta_cov_lq=boot.ci(vec[(xa, "cov")], vec[(xb, "cov")], "lq"),
                                       delta_plur_lq=boot.ci(vec[(xa, "plurality")], vec[(xb, "plurality")], "lq"))
    primary = f"greedy_cov@k{k0} - topk_acc@k{k0}"
    if primary in out:
        c, a = out[primary]["delta_coverage"], out[primary]["delta_plurality"]
        out[primary]["PRIMARY_success"] = bool(c["est"] >= 0.03 and c["lo"] > 0 and a["est"] <= -0.01 and a["hi"] < 0)
    return out


def summarise(vec, info, boot, ev, man):
    res = {}
    for key, i in info.items():
        S = [ev.models.index(m) for m in i["models"]]
        cov, plur = vec[(key, "cov")], vec[(key, "plurality")]
        r = dict(models=i["models"], selected_aggregator=i["selected_aggregator"], coverage=boot.ci(cov), plurality=boot.ci(plur),
                 coverage_worst=boot.ci(cov, kind="worst"), plurality_worst=boot.ci(plur, kind="worst"), coverage_lq=boot.ci(cov, kind="lq"),
                 plurality_lq=boot.ci(plur, kind="lq"), decomposition=decomposition(cov, plur, boot), repeatability=repeatability(man, ev, S))
        r["aggregators"] = {an: boot.ci(vec[(key, an)]) for an in aggregators()}
        if "greedy" in key or "topk" in key:
            r["mechanism"] = mechanism(man, ev, S, vec, boot, plur)
        res[key] = r
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["calibration", "test"], required=True)
    ap.add_argument("--variant", choices=["primary", "alt"], default="primary")
    a = ap.parse_args()
    avail = [m for m in MODELS if (OUT / m.split("/")[-1] / "calibration_primary.json").exists()]
    names = [m.split("/")[-1] for m in avail]
    cal, cman = load_bench("calibration", "primary", names)
    ctm = cman.template.to_numpy()
    if a.mode == "calibration":
        ut = np.unique(ctm); rng = np.random.default_rng(1); half = set(rng.permutation(ut)[: len(ut) // 2])
        isA = np.array([t in half for t in ctm])
        parts = [(np.flatnonzero(~isA), np.flatnonzero(isA)), (np.flatnonzero(isA), np.flatnonzero(~isA))]
        vec_all, info, rules = {}, None, None
        for tr, te in parts:
            rules, v, info, evk = run_pass(sub(cal, tr), sub(cal, te), ctm[tr])
            for k, x in v.items():
                vec_all.setdefault(k, np.zeros(cal.n))[te] = x
        ev, man = cal, cman
        boot = Boot(ev.g, ev.G, ctm)
        ev_k = Bench(ev.E[:, rules["kept"]], ev.codes[:, rules["kept"]], ev.gold, ev.g, ev.group_names, [ev.models[i] for i in rules["kept"]], -1)
        rules_full = calibration_rules(cal)
        vec, k0 = vec_all, rules_full["primary_k"]
    else:
        ev, man = load_bench("test", a.variant, names)
        rules_full = calibration_rules(cal)
        _, vec, info, ev_k = run_pass(cal, ev, ctm)
        boot = Boot(ev.g, ev.G, man.template.to_numpy())
        k0 = rules_full["primary_k"]
    out = dict(mode=a.mode, variant=a.variant, pool=names, rules=rules_full, countries=ev.group_names,
               n_items=int(ev.n), n_per_country={c: int((ev.g == i).sum()) for i, c in enumerate(ev.group_names)},
               contrasts=contrasts(vec, info, boot, k0), ensembles=summarise(vec, info, boot, ev_k, man))
    dest = ROOT / "experiments" / f"e12_blend_analysis_{a.mode}_{a.variant}.json"
    dest.write_text(json.dumps(out, indent=1, default=float))
    print("wrote", dest.name, "| pool", len(names), "excluded", rules_full["excluded"], "k", k0, "matched", rules_full["matched"])


if __name__ == "__main__":
    main()
