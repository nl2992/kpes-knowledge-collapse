"""Figure 1: ensemble error = unavailability + suppression (plurality vote), per pool and k,
for top-k vs greedy-coverage selection. Reads experiments/e08_summary*.json; writes
paper/fig_decomp.pdf. Palette: dataviz reference slots 1-2 (validated, light mode)."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
BLUE, ORANGE, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#1f1f1e", "#6b6a64", "#e4e3de"
POOLS = [("", "HELM MMLU"), ("_llmrouterbench", "LRB small (20 open)"), ("_llmrouterbench_flagship", "LRB flagship (12)")]
KS = ["2", "3", "5", "8"]
SELS = [("topk_accuracy", "top-k"), ("greedy_coverage", "coverage")]

plt.rcParams.update({"font.size": 7, "font.family": "serif", "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED})
fig, axes = plt.subplots(1, 3, figsize=(6.3, 1.9), constrained_layout=True)
for ax, (sfx, title) in zip(axes, POOLS):
    T = json.load(open(HERE / f"e08_summary{sfx}.json"))["table"]
    w, x = 0.36, 0
    ticks, labels = [], []
    for k in KS:
        for j, (sel, short) in enumerate(SELS):
            v = T[k][sel]["plurality"]
            u, s = 100 * v["dec_unavailable"], 100 * v["dec_suppressed"]
            pos = x + (j - 0.5) * (w + 0.04)
            ax.bar(pos, u, w, color=BLUE, edgecolor="white", linewidth=1.0)
            ax.bar(pos, s, w, bottom=u, color=ORANGE, edgecolor="white", linewidth=1.0)
        ticks.append(x); labels.append(f"k={k}")
        x += 1
    ax.set_xticks(ticks, labels)
    ax.set_title(title, fontsize=7.5, color=INK)
    ax.grid(axis="y", color=GRID, linewidth=0.5); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.02)
axes[0].set_ylabel("error rate (%)")
handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)]
fig.legend(handles, ["unavailable (all selected models wrong)", "suppressed (a selected model right, vote wrong)"],
           loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=6.5)
out = HERE.parent / "paper" / "fig_decomp.pdf"
fig.savefig(out, bbox_inches="tight")
fig.savefig(out.with_suffix(".png"), dpi=200, bbox_inches="tight")
print("wrote", out)
