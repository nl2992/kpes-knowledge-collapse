"""E26 figure: recovery vs destruction (relative to plurality of the same ensemble). Panel A BLEnD corrected scoring (retrospective, k=3 top-k, fit on calibration);
Panel B INCLUDE held-out test (frozen config). Writes experiments/e26_recovery_destruction.json; the figure is drawn by paper/figures/fig8_recovery_destruction.py."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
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
print(json.dumps(res))
