"""E26 figure: recovery vs destruction (relative to plurality of the same ensemble). Panel A BLEnD corrected scoring (retrospective, k=3 top-k, fit on calibration);
Panel B INCLUDE held-out test (frozen config). Writes paper/figs/fig_recovery_destruction.pdf and experiments/e26_recovery_destruction.json."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from e23_reanalysis import AGG, load  # noqa: E402
from kpes.aggregate import check_candidates, correct_of  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402
SHOW = {"group_competence": "group competence", "dawid_skene": "Dawid-Skene", "stacked": "stacker", "family_balanced": "family-balanced", "r2_prob_average": "R2 prob. avg", "r3_specialist": "R3 (codes)", "r4_gate": "R4 (codes)", "r3p_specialist": "R3p (KPES-R)", "r4p_gate": "R4p gate"}
res = {}
for bench in ("blend", "include"):
    cal, te = load(bench); c = bl.Cal(cal); S = bl.topk_accuracy(c, 3); xs = {}
    for an, mk in AGG.items():
        ag = mk().fit(cal, S); p = ag.predict(te)
        if an != "r2_prob_average": check_candidates(te, S, p)
        xs[an] = correct_of(te, p, S, c.acc)
    res[bench] = {an: [int(((xs["plurality"] == 0) & (xs[an] == 1)).sum()), int(((xs["plurality"] == 1) & (xs[an] == 0)).sum())] for an in SHOW}
    res[bench]["n_test"] = int(te.n)
(ROOT / "experiments/e26_recovery_destruction.json").write_text(json.dumps(res, indent=1))
fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.0))
for ax, (bench, title) in zip(axs, (("blend", "BLEnD, corrected scoring (retrospective)"), ("include", "INCLUDE held-out test"))):
    mx = max(max(v) for k, v in res[bench].items() if k != "n_test") * 1.1
    ax.plot([0, mx], [0, mx], color="0.6", lw=0.8, ls="--"); ax.set_xlim(0, mx); ax.set_ylim(0, mx)
    for an, lab in SHOW.items():
        r, d = res[bench][an]; hl = an == "r3p_specialist"
        ax.scatter(d, r, s=26 if hl else 16, color="#c0392b" if hl else "#34495e", zorder=3)
        ax.annotate(lab, (d, r), fontsize=5.5, xytext=(2, 2), textcoords="offset points")
    ax.set_title(title, fontsize=7.5); ax.set_xlabel("correct plurality answers destroyed", fontsize=7); ax.set_ylabel("plurality errors recovered", fontsize=7); ax.tick_params(labelsize=6)
    for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout(); (ROOT / "paper/figs").mkdir(exist_ok=True); fig.savefig(ROOT / "paper/figs/fig_recovery_destruction.pdf")
print(json.dumps(res))
