"""Fig 4: composition of plurality-vote ensemble error per pool and k, top-k vs greedy coverage.
Error = unavailable + suppressed; suppressed split into outvoted / fragmented / tie lost.
Reads experiments/e08_summary*.json -> table[k][sel].plurality.dec_*, suppression_types[k][sel].overall."""
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from style import FULL, PALETTE, POOLS, apply_publication_style, finalize_figure, load, panel_label

apply_publication_style()
KS = ["2", "3", "5", "8"]
SELS = [("topk_accuracy", "T"), ("greedy_coverage", "C")]
PARTS = [  # key, label, color, hatch
    ("unavailable", "unavailable (no member right)", PALETTE["blue_secondary"], None),
    ("outvoted", "outvoted by a wrong answer", PALETTE["red_strong"], None),
    ("fragmented", "correct support fragmented", PALETTE["red_2"], "////"),
    ("tie_lost", "tie lost", PALETTE["red_1"], "...."),
]

fig, axes = plt.subplots(1, 3, figsize=(FULL, 1.95), gridspec_kw={"wspace": 0.22})
w, gap = 0.36, 0.05
for i, (ax, (sfx, title)) in enumerate(zip(axes, POOLS)):
    E = load(f"e08_summary{sfx}.json")
    ymax = 0
    for xi, k in enumerate(KS):
        tops = [0.0, 0.0]
        for j, (sel, short) in enumerate(SELS):
            v = E["table"][k][sel]["plurality"]
            st = E["suppression_types"][k][sel]["overall"]
            unav, supp = 100 * v["dec_unavailable"], 100 * v["dec_suppressed"]
            vals = {"unavailable": unav, "outvoted": supp * st["outvoted"],
                    "fragmented": supp * st["fragmented"], "tie_lost": supp * st["tie_lost"]}
            pos = xi + (j - 0.5) * (w + gap)
            bottom = 0.0
            for key, _, c, h in PARTS:
                ax.bar(pos, vals[key], w, bottom=bottom, color=c, hatch=h,
                       edgecolor="white" if h is None else PALETTE["red_strong"], linewidth=0.4)
                bottom += vals[key]
            ax.bar(pos, bottom, w, fill=False, edgecolor=PALETTE["ink"], linewidth=0.6)
            ax.text(pos, -0.02, short, ha="center", va="top", fontsize=7, color=PALETTE["neutral_dark"],
                    transform=ax.get_xaxis_transform())
            if sel == "topk_accuracy":
                share = 100 * v["dec_suppression_share_of_error"]
            tops[j] = bottom
            ymax = max(ymax, bottom)
        # suppressed share of top-k's error, centred over the pair
        ax.annotate(f"{share:.0f}%", (xi, max(tops)), xytext=(0, 1.5), textcoords="offset points",
                    ha="center", va="bottom", fontsize=7, color=PALETTE["red_strong"], fontweight="bold")
    ax.set_xticks(range(len(KS)), [f"$k$={k}" for k in KS])
    ax.tick_params(axis="x", length=0, pad=10)
    ax.set_ylim(0, ymax * 1.13)
    ax.yaxis.set_major_locator(plt.MaxNLocator(5, integer=True))
    ax.set_xlim(-0.6, len(KS) - 0.4)
    ax.set_title(title, fontsize=7.5, fontweight="bold", pad=3)
    ax.grid(axis="y", color=PALETTE["neutral"], lw=0.4)
    ax.set_axisbelow(True)
    panel_label(ax, "abc"[i], x=-0.1, y=1.03)
axes[0].set_ylabel("ensemble error (%)")
handles = [Patch(facecolor=c, hatch=h, edgecolor="white" if h is None else PALETTE["red_strong"], lw=0.4, label=l)
           for _, l, c, h in PARTS]
fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.97), ncol=4,
           fontsize=7, handlelength=1.4, columnspacing=1.0, handletextpad=0.4)
finalize_figure(fig, "fig4_composition")
