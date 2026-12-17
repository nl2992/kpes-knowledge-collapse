"""E66: DFPE reimplementation exactly as reports/upgrade_v3/e66_dfpe_protocol.md. Writes experiments/e66_dfpe.json."""
import collections, json, sys
from pathlib import Path
import numpy as np, torch
from sklearn.cluster import DBSCAN
from transformers import AutoModel, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from kpes.aggregate import Plurality, correct_of, weighted_vote  # noqa: E402
from kpes.data import LRB_FLAGSHIP, load_llmrouterbench  # noqa: E402
from kpes.protocol import Bench, grouped_split, load_bench  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402

LRB = ROOT / "data/raw/llmrouterbench/extract/bench-release"
ENC = ROOT / "data/raw/models/all-MiniLM-L6-v2"
CACHE = ROOT / "experiments/results/e66"
SETTINGS = {"main": (0.05, 5.0, 1e-4), "balanced": (0.5, 7.0, 1e-3)}  # q, beta, eps
SEEDS, NB = range(5), 2000


def texts(name, b):
    """raw_output for every (question, model), aligned with the bench rows."""
    E, _, _, groups, models, qids = load_llmrouterbench(
        pool_models=LRB_FLAGSHIP if "flagship" in name else None,
        exclude_datasets=("simpleqa",) if "flagship" in name else ())
    assert models == list(b.models) and np.array_equal(E, b.E) and list(groups) == [b.group_names[i] for i in b.g]
    want = collections.defaultdict(dict)  # dataset path -> {index: row}
    for row, qid in enumerate(qids):
        ds, q = qid.rsplit("/", 1)
        want[ds][q] = row
    out = [[None] * len(models) for _ in qids]
    for ds, rows in want.items():
        for j, m in enumerate(models):
            files = list((LRB / ds / m).glob("*.json"))
            assert files, (ds, m)
            for r in json.loads(sorted(files)[-1].read_text(encoding="utf-8"))["records"]:
                row = rows.get(str(r["index"]))
                if row is not None:
                    out[row][j] = str(r.get("raw_output") or "")
    assert all(t is not None for row in out for t in row)
    return out


def embed(name, b):
    path = CACHE / f"emb_{name}.npy"
    if path.exists():
        return np.load(path)
    T = texts(name, b)
    tok = AutoTokenizer.from_pretrained(ENC, local_files_only=True)
    model = AutoModel.from_pretrained(ENC, local_files_only=True, use_safetensors=True).eval().cuda()
    flat = [t[:8000] for row in T for t in row]  # far beyond 256 word pieces; only saves tokenizer time
    order = np.argsort([len(t) for t in flat], kind="stable")
    Z = np.zeros((len(flat), 384), np.float32)
    with torch.inference_mode():
        for i in range(0, len(flat), 256):
            ix = order[i:i + 256]
            enc = tok([flat[k] for k in ix], padding=True, truncation=True, max_length=256, return_tensors="pt").to("cuda")
            h = model(**enc).last_hidden_state
            mask = enc["attention_mask"].unsqueeze(-1)
            v = (h * mask).sum(1) / mask.sum(1)
            Z[ix] = torch.nn.functional.normalize(v, dim=1).cpu().numpy()
            if i % 25600 == 0:
                print(name, i, len(flat), flush=True)
    Z = Z.reshape(b.n, len(b.models), 384)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(path, Z)
    return Z


def dfpe(b, Z, cal, test, q, beta, eps):
    """Correctness and selected-set coverage on test questions, plus cluster and selection counts."""
    bc = b.subset(cal)
    overall = 1 - bc.E.mean(0)
    ok, cov, ncl, nsel = np.zeros(len(test)), np.zeros(len(test)), [], []
    for gi in range(b.G):
        c, t = cal[b.g[cal] == gi], np.flatnonzero(b.g[test] == gi)
        acc = 1 - b.E[c].mean(0)
        F = Z[c].astype(np.float64).mean(0)
        lab = DBSCAN(eps=eps, min_samples=1, metric="cosine").fit_predict(F)
        thr = np.quantile(acc, q)
        S = []
        for cl in np.unique(lab):
            alive = [m for m in np.flatnonzero(lab == cl) if acc[m] >= thr]
            if alive:
                S.append(int(max(alive, key=lambda m: (acc[m], overall[m]))))
        bt = b.subset(test[t])
        W = np.tile(np.exp(beta * acc[S]) / np.exp(beta * acc[S]).sum(), (bt.n, 1))
        ok[t] = correct_of(bt, weighted_vote(bt, S, W, overall), S, overall)
        cov[t] = (bt.E[:, S] == 0).any(1)
        ncl.append(len(np.unique(lab)))
        nsel.append(len(S))
    return ok, cov, float(np.mean(ncl)), float(np.mean(nsel))


def analyse(name):
    b = load_bench(name)
    Z = embed(name, b)
    M = len(b.models)
    W = np.vstack([np.ones(b.n), np.random.default_rng(20261216).poisson(1.0, (NB, b.n)).astype(float)])
    in_pool = (b.E == 0).any(1)
    vals, info = collections.defaultdict(list), collections.defaultdict(list)
    for seed in SEEDS:
        cal, test = grouped_split(b, seed)
        bc, bt = b.subset(cal), b.subset(test)
        c = bl.Cal(bc)
        w = W[:, test]

        def add(key, x):
            vals[key].append((w @ x) / w.sum(1))

        for key, (q, beta, eps) in SETTINGS.items():
            ok, cov, ncl, nsel = dfpe(b, Z, cal, test, q, beta, eps)
            assert (ok <= cov).all()
            add(f"dfpe_{key}", ok)
            add(f"{key}:pool_absence", 1.0 - in_pool[test])
            add(f"{key}:selection_omission", in_pool[test] - cov)
            add(f"{key}:suppression", cov - ok)
            info[f"{key}:clusters"].append(ncl)
            info[f"{key}:selected"].append(nsel)
        best = bl.best_single(c)
        add("best_single", correct_of(bt, Plurality().fit(bc, best).predict(bt), best, c.acc))
        everyone = list(range(M))
        add("all_plurality", correct_of(bt, Plurality().fit(bc, everyone).predict(bt), everyone, c.acc))
        acc = 1 - bc.E.mean(0)
        ag = np.stack([1 - b.E[cal[b.g[cal] == gi]].mean(0) for gi in range(b.G)])
        X = np.exp(5.0 * ag[bt.g])
        add("all_subject_exp", correct_of(bt, weighted_vote(bt, everyone, X, acc), everyone, c.acc))
        top = bl.topk_accuracy(c, 8)
        add("top8_plurality", correct_of(bt, Plurality().fit(bc, top).predict(bt), top, c.acc))
        from kpes.aggregate import GroupExpWeighted
        add("top8_subject_exp", correct_of(bt, GroupExpWeighted().fit(bc, top).predict(bt), top, c.acc))
    mean = {k: np.mean(v, axis=0) for k, v in vals.items()}

    def ci(x):
        return {"est": float(x[0]), "lo": float(np.percentile(x[1:], 2.5)), "hi": float(np.percentile(x[1:], 97.5))}

    arms = ["best_single", "all_plurality", "all_subject_exp", "top8_plurality", "top8_subject_exp"]
    out = {"n_questions": int(b.n), "n_models": M, "n_datasets": b.G,
           "accuracy": {k: ci(mean[k]) for k in ["dfpe_main", "dfpe_balanced", *arms]}}
    for key in SETTINGS:
        out[key] = {"minus": {a: ci(mean[f"dfpe_{key}"] - mean[a]) for a in arms},
                    "split": {t: ci(mean[f"{key}:{t}"]) for t in ("pool_absence", "selection_omission", "suppression")},
                    "clusters_per_dataset": float(np.mean(info[f"{key}:clusters"])),
                    "selected_per_dataset": float(np.mean(info[f"{key}:selected"]))}
    return out


if __name__ == "__main__":
    out = {name: analyse(name) for name in ("llmrouterbench", "llmrouterbench_flagship")}
    (ROOT / "experiments/e66_dfpe.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
