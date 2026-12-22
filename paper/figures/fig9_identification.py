"""Fig 9: from available knowledge to realised accuracy (E31, INCLUDE, 8,900 items; retrospective development analysis).
Reads experiments/e31_diagnosis.json; writes fig9_identification.{pdf,png}. Every number printed in the figure is computed from the JSON."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from style import FULL, PALETTE, apply_publication_style, finalize_figure, load

apply_publication_style()
E = load("e31_diagnosis.json")
n = E["n_items"]
avail, lost = E["pooled_always_challenge"]["recovered"], E["pooled_always_challenge"]["destroyed"]
rec, des = E["pooled_r3p_actual_dp_gt0"]["recovered"], E["pooled_r3p_actual_dp_gt0"]["destroyed"]
auc = E["pooled_auc_dp"]
net = rec - des
head, real = 100 * avail / n, 100 * net / n

fig, ax = plt.subplots(figsize=(FULL, 1.45))
ax.set_xlim(0, 10); ax.set_ylim(0.8, 10); ax.axis("off")


def box(x, w, y, h, fc, title, body):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc=fc, ec="black", lw=0.6))
    ax.text(x + w / 2, y + h - 0.5, title, ha="center", va="top", fontsize=7.6, color=PALETTE["ink"])
    ax.text(x + w / 2, y + h - 1.6, body, ha="center", va="top", fontsize=7.4, color=PALETTE["ink"], linespacing=1.2)


box(0.1, 3.0, 4.6, 5.4, PALETTE["blue_light"], "Available", f"{avail:,} items where a\nchallenger member is right\nand plurality is wrong\n(oracle headroom +{head:.1f} pp)")
box(3.5, 3.0, 4.6, 5.4, PALETTE["red_1"], "Identification", f"recovery vs. destruction\nAUROC {auc:.2f}\nover {avail + lost:,} pairs\nwhere exactly one is right")
box(6.9, 3.0, 4.6, 5.4, PALETTE["green_1"], "Realised", f"+{rec} recovered\n$-${des} destroyed\nnet +{net} items\n(+{real:.2f} pp of {n:,})")
for x0 in (3.15, 6.55):
    ax.annotate("", xy=(x0 + 0.3, 7.3), xytext=(x0, 7.3), arrowprops=dict(arrowstyle="-|>", lw=0.8, color="black"))

# realised fraction of headroom, drawn to scale
ax.add_patch(FancyBboxPatch((0.1, 2.6), 9.8, 1.0, boxstyle="square,pad=0", fc=PALETTE["blue_light"], ec="none"))
ax.add_patch(FancyBboxPatch((0.1, 2.6), 9.8 * real / head, 1.0, boxstyle="square,pad=0", fc=PALETTE["blue_main"], ec="none"))
ax.text(0.1, 2.3, f"Share of oracle headroom realised: {real:.1f} of {head:.1f} points ({100 * net / avail:.1f}%)", fontsize=7.4, va="top", color=PALETTE["ink"])
finalize_figure(fig, "fig9_identification")
