"""Fig 8: plurality errors recovered versus correct plurality answers destroyed, per aggregator (E26).
Reads experiments/e26_recovery_destruction.json (written by experiments/e26_figure.py); writes fig8_recovery_destruction.{pdf,png}."""
import matplotlib.pyplot as plt
from style import FULL, PALETTE, apply_publication_style, finalize_figure, load, panel_label

apply_publication_style()
R = load("e26_recovery_destruction.json")
NAME = {"group_competence": "group competence", "dawid_skene": "Dawid-Skene", "stacked": "stacker", "family_balanced": "family-balanced",
        "r2_prob_average": "R2 prob. avg", "r3_specialist": "R3", "r4_gate": "R4", "r3p_specialist": "KPES-R (R3p)", "r4p_gate": "R4p gate"}
TITLE = {"blend": "BLEnD, corrected scoring", "include": "INCLUDE held-out test"}
# label placement per panel: (dx, dy) in points, horizontal and vertical alignment; coincident points share one label
POS = {"blend": {"group competence": (-4, -8, "right", "top"), "R2 prob. avg": (-6, 2, "right", "center"), "R3, R4": (6, -3, "left", "center"),
                 "KPES-R (R3p), R4p gate": (-7, 2, "right", "center")},
       "include": {"group competence": (6, -3, "left", "center"), "R2 prob. avg": (-7, -2, "right", "center"), "family-balanced": (6, -3, "left", "center"),
                   "KPES-R (R3p)": (-7, 3, "right", "center"), "R3": (6, -3, "left", "center"), "R4": (9, -2, "left", "center"), "R4p gate": (-3, 6, "right", "bottom")}}

fig, axes = plt.subplots(1, 2, figsize=(FULL, 2.55), gridspec_kw={"wspace": 0.28})
for ax, bench, letter in zip(axes, ("blend", "include"), "ab"):
    res = R[bench]; mx = 180 if bench == "blend" else 80; xmax = mx if bench == "blend" else 105
    ax.plot([0, mx], [0, mx], color=PALETTE["neutral_dark"], lw=0.8, ls="--", zorder=1)
    ax.set_xlim(-mx * 0.02, xmax); ax.set_ylim(-mx * 0.02, mx)
    groups = {}
    for k, v in res.items():
        if k == "n_test": continue
        groups.setdefault((v[1], v[0]), []).append(NAME[k])
    for (d, r), names in groups.items():
        hl = "KPES-R (R3p)" in names
        ax.scatter(d, r, s=34 if hl else 22, color=PALETTE["red_strong"] if hl else PALETTE["blue_main"], edgecolor="white", linewidth=0.5, zorder=3)
        if d == 0 and r == 0: continue
        lab = ", ".join(names); dx, dy, ha, va = POS[bench][lab]
        ax.annotate(lab, (d, r), xytext=(dx, dy), textcoords="offset points", fontsize=7, ha=ha, va=va, color=PALETTE["ink"])
    ax.annotate("Dawid-Skene, stacker" + (", family-balanced" if bench == "blend" else ""), (0, 0), xytext=(10, 30 if bench == "blend" else 14), textcoords="offset points", fontsize=7,
                arrowprops=dict(arrowstyle="-", lw=0.5, color=PALETTE["neutral_dark"]), color=PALETTE["ink"], va="bottom")
    ax.set_xticks(range(0, mx + 1, 50 if bench == "blend" else 20)); ax.set_yticks(range(0, mx + 1, 50 if bench == "blend" else 20))
    ax.set_title(TITLE[bench], fontsize=8.5, pad=4)
    ax.set_xlabel("correct plurality answers destroyed"); ax.set_ylabel("plurality errors recovered")
    ax.grid(color=PALETTE["neutral"], lw=0.4, ls="--"); ax.set_axisbelow(True)
    panel_label(ax, letter, x=-0.2)
finalize_figure(fig, "fig8_recovery_destruction")
