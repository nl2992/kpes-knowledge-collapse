"""Fig 6: CulturalBench-Easy (1,227 MCQs, 9 regions), 10-model pool.
(a) worst-region oracle coverage vs k per selector (e02/e04_summary_culturalbench.json);
(b) plurality error composition, top-k (T) vs greedy coverage (C) (e08_summary_culturalbench.json);
(c, d) voted accuracy at k=8, overall and worst region: plurality (open), subject competence (filled),
range over all aggregators (bar); dashed = best single model (e08_summary_culturalbench.json)."""
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from style import FULL, PALETTE, SELECTORS, apply_publication_style, finalize_figure, load, panel_label

apply_publication_style()
KS = ["2", "3", "5", "8"]
SELS = ["topk_accuracy", "greedy_coverage", "pairwise_diverse", "kpes2"]
cov = {k: {**load("e02_summary_culturalbench.json")["table"][k], **load("e04_summary_culturalbench.json")["table"][k]}
       for k in KS}
E = load("e08_summary_culturalbench.json")

fig, axes = plt.subplots(1, 4, figsize=(FULL, 1.95), gridspec_kw={"wspace": 0.42, "width_ratios": [1, 1.25, 0.8, 0.8]})
a, b, c, d = axes

# (a) worst-region oracle coverage
x = [int(k) for k in KS]
a.axhline(100 * cov["8"]["best_single"]["cov_worst"], color=PALETTE["neutral_dark"], ls="--", lw=0.9)
for s in SELS:
    name, col, m = SELECTORS[s]
    a.plot(x, [100 * cov[k][s]["cov_worst"] for k in KS], marker=m, color=col, ms=3.5, lw=1.0, mec="white", mew=0.4)
a.set_xticks(x)
a.set_xlabel("$k$", labelpad=1)
a.set_ylabel("worst-region coverage (%)")
a.grid(color=PALETTE["neutral"], lw=0.4)
a.set_axisbelow(True)
panel_label(a, "a", x=-0.28, y=1.03)

# (b) error composition
PARTS = [("unavailable", PALETTE["blue_secondary"], None), ("outvoted", PALETTE["red_strong"], None),
         ("fragmented", PALETTE["red_2"], "////"), ("tie_lost", PALETTE["red_1"], "....")]
w, gap = 0.36, 0.05
for xi, k in enumerate(KS):
    tops = []
    for j, (sel, short) in enumerate([("topk_accuracy", "T"), ("greedy_coverage", "C")]):
        v = E["table"][k][sel]["plurality"]
        st = E["suppression_types"][k][sel]["overall"]
        unav, supp = 100 * v["dec_unavailable"], 100 * v["dec_suppressed"]
        vals = {"unavailable": unav, "outvoted": supp * st["outvoted"], "fragmented": supp * st["fragmented"],
                "tie_lost": supp * st["tie_lost"]}
        pos = xi + (j - 0.5) * (w + gap)
        bottom = 0.0
        for key, col, h in PARTS:
            b.bar(pos, vals[key], w, bottom=bottom, color=col, hatch=h,
                  edgecolor="white" if h is None else PALETTE["red_strong"], linewidth=0.4)
            bottom += vals[key]
        b.bar(pos, bottom, w, fill=False, edgecolor=PALETTE["ink"], linewidth=0.6)
        b.text(pos, -0.02, short, ha="center", va="top", fontsize=7, color=PALETTE["neutral_dark"],
               transform=b.get_xaxis_transform())
        tops.append(bottom)
        if sel == "topk_accuracy":
            share = 100 * v["dec_suppression_share_of_error"]
    b.annotate(f"{share:.0f}%", (xi, max(tops)), xytext=(0, 1.5), textcoords="offset points", ha="center",
               va="bottom", fontsize=7, color=PALETTE["red_strong"], fontweight="bold")
b.set_xticks(range(len(KS)), [f"$k$={k}" for k in KS])
b.tick_params(axis="x", length=0, pad=10)
b.set_ylim(0, b.get_ylim()[1] * 1.12)
b.set_ylabel("ensemble error (%)")
b.grid(axis="y", color=PALETTE["neutral"], lw=0.4)
b.set_axisbelow(True)
panel_label(b, "b", x=-0.2, y=1.03)

# (c, d) voted accuracy at k=8
for ax, key, lab, letter in [(c, "acc_overall", "overall acc. (%)", "c"), (d, "acc_worst", "worst-region acc. (%)", "d")]:
    T = E["table"]["8"]
    ax.axhline(100 * T["best_single"]["plurality"][key], color=PALETTE["neutral_dark"], ls="--", lw=0.9)
    for i, s in enumerate(SELS):
        name, col, m = SELECTORS[s]
        accs = [100 * v[key] for v in T[s].values()]
        ax.vlines(i, min(accs), max(accs), color=col, lw=2.2, alpha=0.35)
        ax.plot(i, 100 * T[s]["plurality"][key], m, ms=5, mfc="white", mec=col, mew=1.2, zorder=4)
        ax.plot(i, 100 * T[s]["subject_competence"][key], m, ms=5, color=col, mec="white", mew=0.5, zorder=5)
    ax.set_xticks(range(len(SELS)), ["T", "C", "P", "K"])
    ax.set_xlim(-0.6, len(SELS) - 0.4)
    ax.set_ylabel(lab, labelpad=1)
    ax.set_title("$k$=8", fontsize=7, pad=2)
    ax.grid(axis="y", color=PALETTE["neutral"], lw=0.4)
    ax.set_axisbelow(True)
    panel_label(ax, letter, x=-0.42, y=1.03)

handles = [Line2D([], [], marker=SELECTORS[s][2], color=SELECTORS[s][1], ls="none", ms=5, label=SELECTORS[s][0])
           for s in SELS]
handles += [Patch(facecolor=col, hatch=h, edgecolor="white" if h is None else PALETTE["red_strong"], lw=0.4,
                  label=lab) for (key, col, h), lab in zip(PARTS, ["unavailable", "outvoted", "fragmented", "tie lost"])]
handles += [Line2D([], [], color=PALETTE["neutral_dark"], ls="--", lw=0.9, label="best single")]
fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.97), ncol=5, fontsize=7,
           handlelength=1.3, handletextpad=0.3, columnspacing=0.8)
finalize_figure(fig, "fig6_cultural")
