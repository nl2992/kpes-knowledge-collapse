"""Shared evaluation protocol for E2-E5: data cache, grouped splits, metrics, paired bootstrap.

Metrics for an ensemble S on a set of questions:
  coverage      oracle coverage = P(at least one model in S correct)
  vote          plurality-vote accuracy (ties -> answer of the member with the best
                calibration accuracy; unparseable answers do not vote)
  worst / worst5  minimum and mean of the 5 lowest per-group values
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from kpes.data import ROOT, load_helm_mmlu

LETTERS = {"A": 0, "B": 1, "C": 2, "D": 3}
N_CODES = 5  # 0-3 = A-D, 4 = invalid / unparseable


@dataclass
class Bench:
    E: np.ndarray        # (n, M) int8, 1 = wrong
    codes: np.ndarray    # (n, M) int8 answer codes
    gold: np.ndarray     # (n,) gold code, or -1 if no model is correct (gold unknown)
    g: np.ndarray        # (n,) int group index
    group_names: list
    models: list
    invalid: int = 4     # answer code that never votes (MMLU: unparseable); negative codes never vote either

    def subset(self, idx):
        return Bench(self.E[idx], self.codes[idx], self.gold[idx], self.g[idx], self.group_names, self.models, self.invalid)

    @property
    def n(self):
        return self.E.shape[0]

    @property
    def G(self):
        return len(self.group_names)


def load_bench(name: str = "helm_mmlu") -> Bench:
    cache = ROOT / "data" / "processed" / f"{name}_bench.npz"
    if cache.exists():
        z = np.load(cache, allow_pickle=True)
        return Bench(z["E"], z["codes"], z["gold"], z["g"], list(z["group_names"]), list(z["models"]),
                     int(z["invalid"]) if "invalid" in z else 4)
    if name in ("llmrouterbench", "llmrouterbench_flagship", "llmrouterbench_flagship_simpleqa"):
        from kpes.data import LRB_FLAGSHIP, load_llmrouterbench
        # simpleqa records store the grader's verdict letter (A correct / B incorrect / C not attempted) in
        # `prediction`, not the model's answer, so answer voting over it is meaningless: the flagship pool excludes it.
        # The "_simpleqa" name keeps the earlier (invalid for voting) pool for the record only.
        E, codes, gold, groups, models, _ = load_llmrouterbench(
            pool_models=LRB_FLAGSHIP if "flagship" in name else None,
            exclude_datasets=("simpleqa",) if name == "llmrouterbench_flagship" else ())
        names, g = np.unique(groups, return_inverse=True)
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, E=E, codes=codes, gold=gold, g=g, group_names=names, models=np.array(models), invalid=-1)
        return Bench(E, codes, gold, g, list(names), models, -1)
    assert name == "helm_mmlu"
    d = load_helm_mmlu()
    codes = np.vectorize(lambda a: LETTERS.get(str(a).strip(), 4), otypes=[np.int8])(d.answers)
    E = d.E.astype(np.int8)
    gold = np.full(len(E), -1, dtype=np.int8)
    for i in range(len(E)):
        ok = np.where(E[i] == 0)[0]
        if len(ok):
            gold[i] = codes[i, ok[0]]
    names, g = np.unique(d.groups, return_inverse=True)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, E=E, codes=codes, gold=gold, g=g, group_names=names, models=np.array(d.models))
    return Bench(E, codes, gold, g, list(names), list(d.models))


def grouped_split(b: Bench, seed: int, frac: float = 0.8):
    """80/20 split by question, stratified by group (each MMLU question is its own unit)."""
    rng = np.random.default_rng(seed)
    cal, test = [], []
    for gi in range(b.G):
        idx = rng.permutation(np.where(b.g == gi)[0])
        c = int(round(frac * len(idx)))
        cal.append(idx[:c])
        test.append(idx[c:])
    return np.sort(np.concatenate(cal)), np.sort(np.concatenate(test))


def covered(b: Bench, S) -> np.ndarray:
    return (b.E[:, list(S)] == 0).any(axis=1).astype(float)


def selectable(b: Bench, S) -> np.ndarray:
    """(n, |S|) bool: member gave a valid, voteable answer (code >= 0 and not the invalid code)."""
    c = b.codes[:, list(S)]
    ok = c >= 0
    if b.invalid >= 0:
        ok &= c != b.invalid
    return ok


def covered_eligible(b: Bench, S) -> np.ndarray:
    """Oracle coverage restricted to correct answers an aggregator could actually select."""
    S = list(S)
    return ((b.E[:, S] == 0) & selectable(b, S)).any(axis=1).astype(float)


def three_stage(b: Bench, S, acc: np.ndarray) -> dict:
    """1-A = (1-C_raw) + (C_raw-C_elig) + (C_elig-A); the middle term is interface/parsing loss."""
    raw, elig = covered(b, S).mean(), covered_eligible(b, S).mean()
    return {"unavailable": 1 - raw, "parsing_loss": raw - elig, "suppressed": elig - float(np.mean(acc)), "error": 1 - float(np.mean(acc))}


def vote_correct(b: Bench, S, rank_acc: np.ndarray) -> np.ndarray:
    """Plurality vote; ties broken by the best-ranked (calibration accuracy) member."""
    S = sorted(S, key=lambda m: -rank_acc[m])
    C = max(int(b.codes[:, list(S)].max()) + 1, N_CODES)
    score = np.zeros((b.n, C + 1))
    rows = np.arange(b.n)
    for r, m in enumerate(S):
        col = np.where(b.codes[:, m] < 0, C, b.codes[:, m])
        score[rows, col] += 1.0 + 0.5 ** (r + 1) / 2
    score[:, C] = -np.inf  # negative codes never win
    if b.invalid >= 0:
        score[:, b.invalid] = -np.inf  # unparseable answers never win
    return answer_correct(b, score.argmax(1), S, rank_acc)


def answer_correct(b: Bench, pred: np.ndarray, S=None, rank_acc=None) -> np.ndarray:
    """Correctness of an aggregate answer code per question.

    With S and rank_acc: the answer is scored by its *representative*, the
    highest-calibration-accuracy member of S that gave exactly that answer (so a
    cached score is never transferred from another model). Without S: correct iff
    some model that gave exactly that answer is scored correct (used for training
    targets). Answers are full, case-sensitive strings, so distinct outputs never merge.
    """
    pred = np.asarray(pred)
    if S is None:
        ok = (b.codes == pred[:, None]) & (b.E == 0) & (pred[:, None] >= 0)
        return ok.any(1).astype(float)
    S = sorted(S, key=lambda m: -rank_acc[m])
    out = np.zeros(b.n)
    done = np.zeros(b.n, dtype=bool)
    for m in S:
        hit = (~done) & (b.codes[:, m] == pred) & (pred >= 0)
        out[hit] = 1.0 - b.E[hit, m]
        done |= hit
    return out


def group_means_strict(x: np.ndarray, g: np.ndarray, G: int) -> np.ndarray:
    """Per-group mean with NaN for groups with no observations (never a silent zero)."""
    c = np.bincount(g, minlength=G).astype(float)
    return np.where(c > 0, np.bincount(g, weights=x, minlength=G) / np.maximum(c, 1), np.nan)


def group_means(x: np.ndarray, g: np.ndarray, G: int) -> np.ndarray:
    s = np.bincount(g, weights=x, minlength=G)
    c = np.bincount(g, minlength=G)
    return s / np.maximum(c, 1)


def summarize(x: np.ndarray, g: np.ndarray, G: int) -> dict:
    pg = np.sort(group_means(x, g, G))
    return {"overall": float(x.mean()), "worst": float(pg[0]), "worst5": float(pg[:5].mean())}


def evaluate(b_test: Bench, S, rank_acc) -> dict:
    cov = summarize(covered(b_test, S), b_test.g, b_test.G)
    vote = summarize(vote_correct(b_test, S, rank_acc), b_test.g, b_test.G)
    return {**{f"cov_{k}": v for k, v in cov.items()}, **{f"vote_{k}": v for k, v in vote.items()}}


def paired_bootstrap_gap(xs_a: list, xs_b: list, gs: list, G: int, stat: str = "worst",
                         n_boot: int = 1000, seed: int = 0, ci: str = "percentile") -> dict:
    """Paired question-level bootstrap of mean over seeds of stat(a) - stat(b).

    xs_a[s], xs_b[s]: per-question indicators for seed s on the same test questions gs[s].
    Questions are resampled within group, so every group keeps its test size.
    """
    rng = np.random.default_rng(seed)

    def stat_of(pg, n_g):  # pg: (B, G) group means; n_g: (G,) sizes
        obs = n_g > 0
        if stat == "overall":  # size-weighted mean of group means (= question mean); no sorting
            return (pg[:, obs] * n_g[obs]).sum(1) / n_g[obs].sum()
        pg = np.sort(pg[:, obs], axis=1)
        if stat == "worst":
            return pg[:, 0]
        return pg[:, :5].mean(1)  # worst5

    point, boots = 0.0, np.zeros(n_boot)
    for a, bb, g in zip(xs_a, xs_b, gs):
        n_g = np.bincount(g, minlength=G)
        pa, pb = np.zeros((n_boot, G)), np.zeros((n_boot, G))
        for gi in np.where(n_g > 0)[0]:
            ix = np.where(g == gi)[0]
            dr = ix[rng.integers(0, len(ix), (n_boot, len(ix)))]
            pa[:, gi], pb[:, gi] = a[dr].mean(1), bb[dr].mean(1)
        point += stat_of(group_means(a, g, G)[None], n_g)[0] - stat_of(group_means(bb, g, G)[None], n_g)[0]
        boots += stat_of(pa, n_g) - stat_of(pb, n_g)
    point /= len(xs_a)
    boots /= len(xs_a)
    if ci == "bca":
        from scipy.stats import norm
        # jackknife: drop one question at a time (only its seed's term changes)
        jack = []
        for a, bb, g in zip(xs_a, xs_b, gs):
            n_g = np.bincount(g, minlength=G).astype(float)
            sa, sb = np.bincount(g, weights=a, minlength=G), np.bincount(g, weights=bb, minlength=G)
            base = stat_of(group_means(a, g, G)[None], n_g.astype(int))[0] - stat_of(group_means(bb, g, G)[None], n_g.astype(int))[0]
            for i in range(len(a)):
                gi = g[i]
                n2 = n_g.copy(); n2[gi] -= 1
                pa = sa / np.maximum(n_g, 1); pb = sb / np.maximum(n_g, 1)
                pa = pa.copy(); pb = pb.copy()
                if n2[gi] > 0:
                    pa[gi] = (sa[gi] - a[i]) / n2[gi]; pb[gi] = (sb[gi] - bb[i]) / n2[gi]
                d = stat_of(pa[None], n2.astype(int))[0] - stat_of(pb[None], n2.astype(int))[0]
                jack.append(point + (d - base) / len(xs_a))
        jack = np.array(jack)
        jm = jack.mean()
        acc_ = ((jm - jack) ** 3).sum() / (6 * (((jm - jack) ** 2).sum()) ** 1.5 + 1e-300)
        z0 = norm.ppf(np.clip((boots < point).mean() + 0.5 * (boots == point).mean(), 1e-6, 1 - 1e-6))
        q = []
        for zq in norm.ppf([0.025, 0.975]):
            q.append(100 * norm.cdf(z0 + (z0 + zq) / (1 - acc_ * (z0 + zq))))
        lo, hi = np.percentile(boots, q)
        return {"gap": float(point), "lo": float(lo), "hi": float(hi), "ci": "bca"}
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"gap": float(point), "lo": float(lo), "hi": float(hi)}


def paired_bootstrap_shared(xs_a: list, xs_b: list, qids: list, gs: list, G: int, stat: str = "worst",
                            n_boot: int = 1000, seed: int = 0) -> dict:
    """Paired bootstrap with ONE Poisson(1) weight per question, shared by every seed /
    replicate in which that question appears (test sets overlap across seeds and E5
    repeats test questions across calibration draws). stat(a) - stat(b) is averaged
    over lists, as in `paired_bootstrap_gap`. Percentile CI; for min statistics
    (worst / worst5) percentile intervals are somewhat biased, which we report."""
    rng = np.random.default_rng(seed)
    uq = np.unique(np.concatenate(qids))
    pos = {q: i for i, q in enumerate(uq)}
    W = rng.poisson(1.0, size=(n_boot, len(uq))).astype(float)

    def stat_rows(sums, cnts):  # (B, G) -> (B,)
        obs = cnts > 0
        if stat == "overall":
            return sums.sum(1) / cnts.sum(1)
        means = np.where(obs, sums / np.maximum(cnts, 1e-12), np.inf)
        srt = np.sort(means, axis=1)
        return srt[:, 0] if stat == "worst" else srt[:, :5].mean(1)

    point, boots = 0.0, np.zeros(n_boot)
    for a, bb, q, g in zip(xs_a, xs_b, qids, gs):
        H = np.zeros((len(g), G)); H[np.arange(len(g)), g] = 1
        w = W[:, [pos[x] for x in q]]
        cnt = w @ H
        boots += stat_rows((w * a) @ H, cnt) - stat_rows((w * bb) @ H, cnt)
        one = np.ones((1, len(g)))
        point += (stat_rows((one * a) @ H, one @ H) - stat_rows((one * bb) @ H, one @ H))[0]
    point /= len(xs_a); boots /= len(xs_a)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"gap": float(point), "lo": float(lo), "hi": float(hi), "ci": "shared-question Poisson bootstrap, percentile"}
