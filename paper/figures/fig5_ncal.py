"""Fig 5: scarce calibration on HELM MMLU (natural subject proportions).
(a) worst-subject oracle coverage vs n_cal at k=8 (means over 50 replicates, e05_summary.json);
(b) KPES-2 minus pairwise-diverse, shared-question bootstrap 95% CI band, k=3,5,8 (shared_ci_e02_e05.json)."""
import matplotlib.pyplot as plt
from style import COL, PALETTE, SELECTORS, apply_publication_style, finalize_figure, load, panel_label

apply_publication_style()
T = load("e05_summary.json")["table"]["natural"]
C = load("shared_ci_e02_e05.json")["E5"]["natural"]
NS = sorted(T, key=int)
x = [int(n) for n in NS]

fig, (a, b) = plt.subplots(1, 2, figsize=(COL, 1.85), gridspec_kw={"wspace": 0.45})
order = ["pairwise_diverse", "kpes2_blend", "kpes2", "kpes3", "greedy_coverage", "topk_accuracy"]
for sel in order:
    name, col, m = SELECTORS[sel]
    y = [100 * T[n]["8"][sel]["cov_worst"] for n in NS]
    a.plot(x, y, marker=m, color=col, ms=3, lw=1.0, mec="white", mew=0.4, label=name,
           ls="--" if sel == "kpes3" else "-", zorder=3 if sel in ("pairwise_diverse", "kpes2") else 2)
a.set_xscale("log")
a.set_xticks(x, ["50", "100", "250", "500", "1k"], fontsize=7.5)
a.minorticks_off()
a.set_xlabel("$n_{\\mathrm{cal}}$ (questions)", labelpad=1)
a.set_ylabel("worst-subject coverage (%)")
a.set_title("$k$=8", fontsize=8, pad=2)
a.grid(color=PALETTE["neutral"], lw=0.4, ls="--")
a.set_axisbelow(True)
panel_label(a, "a", x=-0.3)

kcol = {"3": PALETTE["neutral_mid"], "5": PALETTE["teal"], "8": PALETTE["red_strong"]}
b.axhline(0, color=PALETTE["ink"], lw=0.8, ls="--")
for k, col in kcol.items():
    g = [100 * C[n][k]["kpes2_minus_pairwise_diverse"]["gap"] for n in NS]
    lo = [100 * C[n][k]["kpes2_minus_pairwise_diverse"]["lo"] for n in NS]
    hi = [100 * C[n][k]["kpes2_minus_pairwise_diverse"]["hi"] for n in NS]
    b.fill_between(x, lo, hi, color=col, alpha=0.14, lw=0)
    b.plot(x, g, marker="o", ms=2.8, color=col, lw=1.0, mec="white", mew=0.4, label=f"$k$={k}")
b.set_xscale("log")
b.set_xticks(x, ["50", "100", "250", "500", "1k"], fontsize=7.5)
b.minorticks_off()
b.set_xlabel("$n_{\\mathrm{cal}}$ (questions)", labelpad=1)
b.set_ylabel("gap (points)")
b.set_yticks([-10, -5, 0, 5]); b.set_ylim(-13, 8)
b.set_title("KPES-2 $-$ pairwise-div.", fontsize=8, pad=2)
b.legend(loc="upper center", ncol=3, fontsize=7.5, handlelength=1.0, handletextpad=0.3, columnspacing=0.8, borderaxespad=0.1)
b.grid(color=PALETTE["neutral"], lw=0.4, ls="--")
b.set_axisbelow(True)
panel_label(b, "b", x=-0.3)

h, l = a.get_legend_handles_labels()
fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.98), ncol=3, fontsize=8,
           handlelength=1.6, handletextpad=0.3, columnspacing=0.8)
finalize_figure(fig, "fig5_ncal")
