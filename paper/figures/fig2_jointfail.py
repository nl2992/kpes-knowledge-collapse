"""Fig 2: empirical joint failure vs pairwise max-ent and 1-factor IRT predictions (HELM MMLU).
Reads experiments/e01b_r1_summary.json -> global[k]."""
import matplotlib.pyplot as plt
from style import COL, PALETTE, apply_publication_style, finalize_figure, load

apply_publication_style()
G = load("e01b_r1_summary.json")["global"]
ks = sorted(G, key=int)
x = [int(k) for k in ks]

fig, ax = plt.subplots(figsize=(COL, 1.75))
ax.axhspan(0.75, 1.0, color=PALETTE["blue_light"], alpha=0.35, lw=0, zorder=0)
ax.axhspan(1.0, 1.25, color=PALETTE["red_1"], alpha=0.45, lw=0, zorder=0)
ax.axhline(1.0, color=PALETTE["ink"], lw=0.8, ls="--", zorder=1)
ax.text(2.6, 0.765, "model over-predicts joint failure", fontsize=7, color=PALETTE["blue_main"], va="bottom")
ax.text(2.6, 1.235, "model under-predicts joint failure", fontsize=7, color=PALETTE["red_strong"], va="top")

series = [("pair", "pairwise max-ent (Ising)", PALETTE["blue_main"], "o", -0.12),
          ("irt", "one-factor IRT (2PL)", PALETTE["red_strong"], "s", 0.12)]
for key, label, c, m, dx in series:
    y = [G[k][f"ratio_{key}"] for k in ks]
    lo = [G[k][f"ratio_{key}"] - G[k][f"ci_{key}"][0] for k in ks]
    hi = [G[k][f"ci_{key}"][1] - G[k][f"ratio_{key}"] for k in ks]
    xs = [v + dx for v in x]
    ax.plot(xs, y, color=c, lw=1.2, zorder=2)
    ax.errorbar(xs, y, yerr=[lo, hi], fmt=m, color=c, ms=4, mec="white", mew=0.6,
                elinewidth=1.0, capsize=2, zorder=3, label=label)
    ax.annotate(f"{y[-1]:.3f}", (xs[-1], y[-1]), xytext=(6, 0), textcoords="offset points",
                fontsize=7, color=c, va="center")

ax.set_xticks(x, [f"$k$={v}" for v in x])
ax.set_xlim(2.5, 9.0)
ax.set_ylim(0.75, 1.25)
ax.set_ylabel(r"$R_{\mathrm{emp}}\,/\,R_{\mathrm{model}}$")
ax.set_xlabel("ensemble size (random $k$-model subsets)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handletextpad=0.3, columnspacing=1.0, borderaxespad=0.1)
finalize_figure(fig, "fig2_jointfail")
