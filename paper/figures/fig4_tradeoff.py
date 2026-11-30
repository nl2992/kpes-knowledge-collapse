"""Fig 4: oracle coverage vs voted accuracy at k=8, overall (row a) and worst group (row b), per pool.
Marker = selector; open = plurality, filled = subject competence, vertical bar = range over all aggregators.
Dashed = best single model, dotted = pool routing.
Reads e08_summary*.json (accuracies, overall coverage) and e02/e04_summary*.json (worst-group coverage;
overall coverage there is identical to e08's)."""
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from style import FULL, PALETTE, POOLS, SELECTORS, apply_publication_style, finalize_figure, load, panel_label

apply_publication_style()
K = "8"
SELS = ["topk_accuracy", "greedy_coverage", "pairwise_diverse", "kpes2"]
ROWS = [("overall", "cov_overall", "acc_overall", "overall"), ("worst", "cov_worst", "acc_worst", "worst-group")]

fig, axes = plt.subplots(2, 3, figsize=(FULL, 2.75), gridspec_kw={"wspace": 0.28, "hspace": 0.5})
for c, (sfx, title) in enumerate(POOLS):
    E = load(f"e08_summary{sfx}.json")["table"][K]
    cov = {**load(f"e02_summary{sfx}.json")["table"][K], **load(f"e04_summary{sfx}.json")["table"][K]}
    for r, (row, ckey, akey, rlabel) in enumerate(ROWS):
        ax = axes[r, c]
        for ref, ls, lab in [("best_single", "--", "best single"), ("pool_routing", ":", "pool routing")]:
            ax.axhline(100 * E[ref]["plurality"][akey], color=PALETTE["neutral_dark"], ls=ls, lw=0.9, zorder=1)
        xs = []
        for sel in SELS:
            name, col, m = SELECTORS[sel]
            x = 100 * cov[sel][ckey]
            xs.append(x)
            accs = [100 * v[akey] for v in E[sel].values()]
            ax.vlines(x, min(accs), max(accs), color=col, lw=2.2, alpha=0.35, zorder=2)
            ax.plot(x, 100 * E[sel]["plurality"][akey], m, ms=5, mfc="white", mec=col, mew=1.2, zorder=4)
            ax.plot(x, 100 * E[sel]["subject_competence"][akey], m, ms=5, color=col, mec="white", mew=0.5, zorder=5)
        span = max(xs) - min(xs)
        ax.set_xlim(min(xs) - max(1.0, 0.15 * span), max(xs) + max(1.0, 0.15 * span))
        if r == 0:
            ax.set_title(title, fontsize=7.5, fontweight="bold", pad=3)
        ax.set_xlabel(f"{rlabel} coverage (%)", labelpad=1)
        if c == 0:
            ax.set_ylabel(f"{rlabel} acc. (%)")
        ax.grid(color=PALETTE["neutral"], lw=0.4)
        ax.set_axisbelow(True)
        if c == 0:
            panel_label(ax, "ab"[r], x=-0.2, y=1.05)

sel_handles = [Line2D([], [], marker=SELECTORS[s][2], color=SELECTORS[s][1], ls="none", ms=5, label=SELECTORS[s][0])
               for s in SELS]
enc_handles = [
    Line2D([], [], marker="o", mfc="white", mec=PALETTE["ink"], ls="none", ms=5, label="plurality"),
    Line2D([], [], marker="o", color=PALETTE["ink"], ls="none", ms=5, label="subject competence"),
    Line2D([], [], color=PALETTE["neutral_mid"], lw=2.2, alpha=0.5, label="range, all aggregators"),
    Line2D([], [], color=PALETTE["neutral_dark"], ls="--", lw=0.9, label="best single"),
    Line2D([], [], color=PALETTE["neutral_dark"], ls=":", lw=0.9, label="pool routing"),
]
fig.legend(handles=sel_handles + enc_handles, loc="lower center", bbox_to_anchor=(0.5, 0.965), ncol=5,
           fontsize=7, handletextpad=0.3, columnspacing=1.0)
finalize_figure(fig, "fig4_tradeoff")
