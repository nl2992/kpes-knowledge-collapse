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


# ---------------------------------------------------------------- one fit/evaluate pass -> per-item vectors and records
def records(man_ev: pd.DataFrame, ev_k: Bench, S, pred, P):
    """Per-item diagnostic records for one ensemble under its plurality prediction (all arrays aligned to ev items)."""
    cov = (ev_k.E[:, S] == 0).any(1)
    plur_ok = (pred == ev_k.gold)
    tags = man_ev.tags.tolist()
    win = np.array([tags[i]["ABCD"[int(pred[i])]] for i in range(len(pred))])
    exp = np.array([np.mean([t in ("US", "UK") for l, t in tags[i].items() if "ABCD".index(l) != int(ev_k.gold[i])]) for i in range(len(pred))])
    Ps = P[:, S]
    right = ev_k.E[:, S] == 0
    single = right.sum(1) == 1
    pc = np.where(right, Ps, 0).sum(1)
    other_max = np.where(right, -1, Ps).max(1)
    return dict(supp=cov & ~plur_ok, win_usuk=np.isin(win, ["US", "UK"]), win_dummy=(win == "dummy"), expected=exp, gold=ev_k.gold.astype(int),
                single=single, stable=single & (pc >= 0.8) & (other_max <= 0.2), low=single & (pc < 0.5))


def run_pass(cal: Bench, ev: Bench, cal_tmpl, man_ev):
    rules = calibration_rules(cal)
    kept = rules["kept"]
    def restrict(b):
        return Bench(b.E[:, kept], b.codes[:, kept], b.gold, b.g, b.group_names, [b.models[i] for i in kept], b.invalid)
    cal_k, ev_k = restrict(cal), restrict(ev)
    P = np.stack(man_ev.p_correct.to_list())[:, kept]
    ck = Cal(cal_k)
    k0 = rules["primary_k"]
    sets = {}
    for ks in sorted({k0, 2, 3, 4}):
        if ks > len(kept):
            continue
        for sn, f in SELECTORS.items():
            sets[f"{sn}@k{ks}"] = f(ck, ks)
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
    vec, info, rec = {}, {}, {}
    for key, S in sets.items():
        vec[(key, "cov")] = (ev_k.E[:, S] == 0).any(1).astype(float)
        sel = pick_aggregator(cal_k, S, cal_tmpl)[0] if "@k" in key else "plurality"
        for an, mk in aggregators().items():
            a = mk().fit(cal_k, S)
            pred = a.predict(ev_k)
            check_candidates(ev_k, S, pred)
            vec[(key, an)] = correct_of(ev_k, pred, S, a.acc)
            if an == "plurality":
                rec[key] = records(man_ev, ev_k, S, pred, P)
        vec[(key, "selected")] = vec[(key, sel)]
        info[key] = dict(models=[ev_k.models[i] for i in S], selected_aggregator=sel)
    return rules, vec, info, rec


def common_low_countries(cal: Bench, k0: int):
    """Four lowest countries by in-sample calibration plurality accuracy of the top-k accuracy ensemble (Addendum 3)."""
    rules = calibration_rules(cal)
    kept = rules["kept"]
    ck = Bench(cal.E[:, kept], cal.codes[:, kept], cal.gold, cal.g, cal.group_names, [cal.models[i] for i in kept], -1)
    S = topk_accuracy(Cal(ck), min(k0, len(kept)))
    a = Plurality().fit(ck, S)
    ok = correct_of(ck, a.predict(ck), S, a.acc)
    acc = np.array([ok[ck.g == i].mean() for i in range(ck.G)])
    return sorted(int(i) for i in np.argsort(acc, kind="stable")[:4])


# ---------------------------------------------------------------- weighted stats and bootstrap
class Boot:
    def __init__(self, g, G, tmpl, common=None, reps=B_REPS, seed=BOOT_SEED):
        ut, ti = np.unique(tmpl, return_inverse=True)
        rng = np.random.default_rng(seed)
        self.W = rng.poisson(1.0, (reps, len(ut))).astype(np.float32)[:, ti]       # (B, n)
        self.H = np.eye(G, dtype=np.float32)[g]                                      # (n, G)
        self.den = self.W @ self.H                                                    # (B, G)
        self.n_g = self.H.sum(0)
        self.common = common

    def rates(self, v):
        v = np.asarray(v, dtype=np.float32)
        point = (v @ self.H) / self.n_g
        return point, (self.W * v) @ self.H / np.maximum(self.den, 1e-9)

    def stat(self, rates, kind):
        if kind == "common":
            return rates[..., self.common].mean(-1)
        r = np.sort(rates, -1)
        return {"macro": rates.mean(-1), "worst": r[..., 0], "lq": r[..., :4].mean(-1)}[kind]

    def ci(self, va, vb=None, kind="macro"):
        """Statistic of va, or statistic(va) - statistic(vb) (difference of statistics, each method's own worst countries)."""
        pa, ba = self.rates(va)
        p, b = self.stat(pa, kind), self.stat(ba, kind)
        if vb is not None:
            pb, bb = self.rates(vb)
            p, b = p - self.stat(pb, kind), b - self.stat(bb, kind)
        lo, hi = np.percentile(b, [2.5, 97.5])
        return dict(est=float(p), lo=float(lo), hi=float(hi))


KINDS = ("macro", "worst", "lq", "common")


def paired(boot, va, vb):
    return {k: boot.ci(va, vb, k) for k in KINDS}


def mechanism(r, g, G):
    s = r["supp"]
    n = int(s.sum())
    out = dict(n_suppressed=n, winner_dummy=int(r["win_dummy"][s].sum()), winner_us_uk=int(r["win_usuk"][s].sum()),
               winner_other=int((~r["win_dummy"][s] & ~r["win_usuk"][s]).sum()))
    cs = [c for c in range(G) if (s & (g == c)).any()]
    if cs:
        out["us_uk_observed_macro"] = float(np.mean([r["win_usuk"][s & (g == c)].mean() for c in cs]))
        out["us_uk_uniform_benchmark_macro"] = float(np.mean([r["expected"][s & (g == c)].mean() for c in cs]))
        out["countries_with_suppressed_items"] = len(cs)
    out["by_gold_letter"] = {L: dict(n=int((s & (r["gold"] == i)).sum()),
                                     observed=float(r["win_usuk"][s & (r["gold"] == i)].mean()) if (s & (r["gold"] == i)).any() else None,
                                     expected=float(r["expected"][s & (r["gold"] == i)].mean()) if (s & (r["gold"] == i)).any() else None)
                             for i, L in enumerate("ABCD")}
    return out


def repeat_summary(r):
    return dict(singleton_correct_items=int(r["single"].sum()), high_confidence_singleton=int(r["stable"].sum()),
                low_probability_singleton=int(r["low"].sum()))


def contrasts(vec, boot, k0, primary_run):
    keys = {k for k, _ in vec}
    out = {}
    for pre in ("", "family_", "matched_"):
        for key in sorted(keys):
            if not key.startswith(pre + "greedy_cov@k") or (pre == "" and key.startswith(("family", "matched"))):
                continue
            tail = key.split("@")[1]
            for other in ("topk_acc", "pairwise_div") if pre == "" else ("topk_acc",):
                kb = f"{pre}{other}@{tail}"
                if kb in keys:
                    out[f"{key} - {kb}"] = dict(coverage=paired(boot, vec[(key, "cov")], vec[(kb, "cov")]),
                                                plurality=paired(boot, vec[(key, "plurality")], vec[(kb, "plurality")]))
    p = f"greedy_cov@k{k0} - topk_acc@k{k0}"
    if p in out:
        c, a = out[p]["coverage"]["macro"], out[p]["plurality"]["macro"]
        out[p]["success_rule"] = dict(delta_C_ge_3pts_and_lo_gt_0=bool(c["est"] >= 0.03 and c["lo"] > 0),
                                      delta_A_le_minus1pt_and_hi_lt_0=bool(a["est"] <= -0.01 and a["hi"] < 0))
        out[p]["PRIMARY_success"] = bool(primary_run and all(out[p]["success_rule"].values()))
        out[p]["no_voting_cost_equivalence"] = bool(a["lo"] > -0.02 and a["hi"] < 0.02)
    return out


def recovery(vec, boot, k0):
    out = {}
    for sn in ("greedy_cov", "topk_acc"):
        key = f"{sn}@k{k0}"
        if (key, "selected") not in vec:
            continue
        sel, plur, cov, single = vec[(key, "selected")], vec[(key, "plurality")], vec[(key, "cov")], vec[("best_single", "plurality")]
        out[key] = dict(selected_minus_plurality=paired(boot, sel, plur), selected_minus_best_single=paired(boot, sel, single),
                        plurality_minus_best_single=paired(boot, plur, single),
                        selected_decomposition=dict(unavailable=boot.ci(1 - cov), suppressed=boot.ci(cov - sel)),
                        aggregators_minus_best_single={an: boot.ci(vec[(key, an)], single) for an in aggregators()})
    return out


def summarise(vec, info, rec, boot, g, G):
    res = {}
    for key, i in info.items():
        cov, plur = vec[(key, "cov")], vec[(key, "plurality")]
        r = dict(models=i["models"], selected_aggregator=i["selected_aggregator"],
                 coverage={k: boot.ci(cov, kind=k) for k in KINDS}, plurality={k: boot.ci(plur, kind=k) for k in KINDS},
                 decomposition=dict(unavailable=boot.ci(1 - cov), suppressed=boot.ci(cov - plur)),
                 repeatability=repeat_summary(rec[key]), aggregators={an: boot.ci(vec[(key, an)]) for an in aggregators()})
        if "greedy" in key or "topk" in key:
            r["mechanism"] = mechanism(rec[key], g, G)
        res[key] = r
    return res


def merge_folds(parts, n):
    """Combine held-out fold outputs into item-aligned arrays; info keeps each fold's membership."""
    vec, rec, info = {}, {}, {}
    for f, (te, v, inf, rc) in enumerate(parts):
        for k, x in v.items():
            vec.setdefault(k, np.full(n, np.nan))[te] = x
        for key, d in rc.items():
            for name, x in d.items():
                rec.setdefault(key, {}).setdefault(name, np.zeros(n, dtype=x.dtype))[te] = x
        for key, d in inf.items():
            info.setdefault(key, dict(models=[], selected_aggregator=[]))
            info[key]["models"].append(d["models"]); info[key]["selected_aggregator"].append(d["selected_aggregator"])
    for k, x in vec.items():
        assert not np.isnan(x).any(), k
    return vec, info, rec


def variant_sensitivity(cal, ctm, prim_ev, prim_man, alt_ev, alt_man, k0, common):
    """Primary vs alternative variant on identical eligible items (fits from primary calibration), and on the unchanged-gold subset."""
    ids = sorted(set(alt_man.item_id))
    pi = prim_man.reset_index(drop=True).reset_index().set_index("item_id").loc[ids, "index"].to_numpy()
    ai = alt_man.reset_index(drop=True).reset_index().set_index("item_id").loc[ids, "index"].to_numpy()
    pe, pm, ae, am = sub(prim_ev, pi), prim_man.iloc[pi].reset_index(drop=True), sub(alt_ev, ai), alt_man.iloc[ai].reset_index(drop=True)
    same = (pm.gold_text.to_numpy() == am.gold_text.to_numpy())
    res = {}
    _, vp, ip, _ = run_pass(cal, pe, ctm, pm)
    _, va, ia, _ = run_pass(cal, ae, ctm, am)
    assert ip == ia
    for cohort, mask in (("all_eligible", np.ones(len(ids), bool)), ("unchanged_gold_text", same)):
        boot = Boot(pe.g[mask], pe.G, pm.template.to_numpy()[mask], common)
        out = dict(n_items=int(mask.sum()))
        for key in (f"greedy_cov@k{k0}", f"topk_acc@k{k0}", "best_single"):
            out[key] = {m: dict(primary=boot.ci(vp[(key, m)][mask]), alt=boot.ci(va[(key, m)][mask]), alt_minus_primary=boot.ci(va[(key, m)][mask], vp[(key, m)][mask]))
                        for m in ("cov", "plurality")}
        gk, tk = f"greedy_cov@k{k0}", f"topk_acc@k{k0}"
        out["contrast_greedy_minus_topk"] = {v: dict(coverage=boot.ci(V[(gk, "cov")][mask], V[(tk, "cov")][mask]),
                                                     plurality=boot.ci(V[(gk, "plurality")][mask], V[(tk, "plurality")][mask])) for v, V in (("primary", vp), ("alt", va))}
        res[cohort] = out
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["calibration", "test"], required=True)
    ap.add_argument("--variant", choices=["primary", "alt"], default="primary")
    a = ap.parse_args()
    names = sorted(m.split("/")[-1] for m in MODELS if (OUT / m.split("/")[-1] / "calibration_primary.json").exists())   # name order = tie order
    cal, cman = load_bench("calibration", "primary", names)
    ctm = cman.template.to_numpy()
    rules_full = calibration_rules(cal)
    k0 = rules_full["primary_k"]
    common = common_low_countries(cal, k0)
    extra = {}
    if a.mode == "calibration":
        ut = np.unique(ctm); rng = np.random.default_rng(1); half = set(rng.permutation(ut)[: len(ut) // 2])
        isA = np.array([t in half for t in ctm])
        parts = []
        for tr, te in ((np.flatnonzero(~isA), np.flatnonzero(isA)), (np.flatnonzero(isA), np.flatnonzero(~isA))):
            _, v, inf, rc = run_pass(sub(cal, tr), sub(cal, te), ctm[tr], cman.iloc[te].reset_index(drop=True))
            parts.append((te, v, inf, rc))
        vec, info, rec = merge_folds(parts, cal.n)
        ev, man = cal, cman
    else:
        ev, man = load_bench("test", a.variant, names)
        if a.variant == "alt":
            pev, pman = load_bench("test", "primary", names)
            extra["variant_sensitivity"] = variant_sensitivity(cal, ctm, pev, pman, ev, man, k0, common)
        _, vec, info, rec = run_pass(cal, ev, ctm, man)
    boot = Boot(ev.g, ev.G, man.template.to_numpy(), common)
    primary_run = (a.mode == "test" and a.variant == "primary")
    out = dict(mode=a.mode, variant=a.variant, pool=names, rules=rules_full, countries=ev.group_names, common_low_countries=[ev.group_names[i] for i in common],
               n_items=int(ev.n), n_per_country={c: int((ev.g == i).sum()) for i, c in enumerate(ev.group_names)},
               contrasts=contrasts(vec, boot, k0, primary_run), recovery=recovery(vec, boot, k0), ensembles=summarise(vec, info, rec, boot, ev.g, ev.G), **extra)
    dest = ROOT / "experiments" / f"e12_blend_analysis_{a.mode}_{a.variant}.json"
    dest.write_text(json.dumps(out, indent=1, default=float))
    print("wrote", dest.name, "| pool", len(names), "excluded", rules_full["excluded"], "k", k0, "matched", bool(rules_full["matched"]))


if __name__ == "__main__":
    main()
