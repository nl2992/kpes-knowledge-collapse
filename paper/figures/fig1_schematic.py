"""Fig 1 (teaser): the ensemble pipeline and the error split it measures.
(a) model pool -> selector -> member answers on a question -> aggregator -> ensemble answer.
(b) error = unavailable + suppressed, with suppression split into outvoted / fragmented / tie lost.
Layout follows the figures4papers schematics (rounded pastel boxes, coloured titles, block arrows,
tinted callout). The only data number (suppression share at k=8) is read from e08_summary*.json."""
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrow, FancyBboxPatch
from style import FULL, PALETTE, POOLS, apply_publication_style, finalize_figure, load

apply_publication_style()
P = PALETTE
W, H = 63.0, 25.0  # canvas units: 1 unit = 0.1 inch
fig = plt.figure(figsize=(FULL, FULL * H / W))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
SYM = dict(fontfamily="DejaVu Sans")


def box(x, y, w, h, fc, ec, title=None, tcolor=None, dashed=False, lw=0.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8",
                                fc=fc, ec=ec, lw=lw, ls="--" if dashed else "-"))
    if title:
        ax.text(x + w / 2, y + h - 0.6, title, ha="center", va="top", fontsize=7.5,
                fontweight="bold", color=tcolor or ec)


def arrow(x0, x1, y, color=P["neutral"]):
    ax.add_patch(FancyArrow(x0, y, x1 - x0, 0, width=0.9, head_width=1.9, head_length=0.9,
                            length_includes_head=True, fc=color, ec=P["neutral_dark"], lw=0.6))


def chip(x, y, label, correct, size=1.7):
    fc, ec, tc = (P["blue_main"], P["blue_main"], "white") if correct else (P["red_1"], P["red_strong"], P["red_strong"])
    ax.add_patch(FancyBboxPatch((x - size / 2, y - size / 2), size, size,
                                boxstyle="round,pad=0,rounding_size=0.35", fc=fc, ec=ec, lw=0.8))
    ax.text(x, y, label, ha="center", va="center", fontsize=7, fontweight="bold", color=tc)


def mark(x, y, ok, fs=8):
    ax.text(x, y, "✓" if ok else "✗", ha="center", va="center", fontsize=fs,
            color=P["blue_main"] if ok else P["red_strong"], fontweight="bold", **SYM)


# ---------------- (a) pipeline ----------------
ya, ha = 13.6, 10.4
ax.text(0.2, H - 0.2, "a", fontsize=10, fontweight="bold", va="top")
# model pool
box(1.0, ya, 9.0, ha, P["blue_light"], P["blue_main"], "Model pool")
sel = {(0, 0), (1, 1), (2, 0), (3, 2), (1, 2)}
for i in range(4):
    for j in range(3):
        on = (i, j) in sel
        ax.add_patch(Circle((2.6 + 1.9 * i, 16.6 + 1.9 * j), 0.62, lw=0.7,
                            fc=P["blue_main"] if on else "white", ec=P["blue_main"] if on else P["neutral_mid"]))
ax.text(5.5, 14.4, "79 / 20 / 12 models", ha="center", fontsize=7, color=P["neutral_dark"])
arrow(10.2, 12.3, ya + ha / 2)

# selector
box(12.4, ya, 10.6, ha, P["green_1"], "#3E7D3E", "Selector")
for r, t in enumerate(["top-$k$ accuracy", "greedy coverage", "pairwise-diverse", "KPES-2 (minimax)"]):
    ax.text(13.3, 20.6 - 1.45 * r, "• " + t, fontsize=7, va="center")
ax.text(17.7, 14.4, "fit on calibration split", ha="center", fontsize=7, style="italic", color=P["neutral_dark"])
arrow(23.2, 25.3, ya + ha / 2)

# member answers on one question
box(25.5, ya, 12.0, ha, "#F4F4F4", P["neutral_dark"], "Ensemble $S$ answers $q$", tcolor=P["ink"])
answers = [("B", False), ("B", False), ("C", True), ("B", False), ("D", False)]
for i, (lab, ok) in enumerate(answers):
    x = 27.3 + 2.1 * i
    ax.add_patch(Circle((x, 20.1), 0.62, fc=P["blue_main"], ec=P["blue_main"], lw=0.7))
    ax.plot([x, x], [19.4, 18.3], color=P["neutral_mid"], lw=0.6)
    chip(x, 17.3, lab, ok)
ax.text(31.5, 14.4, "correct answer: C ($k$=5)", ha="center", fontsize=7, color=P["neutral_dark"])
arrow(37.7, 39.8, ya + ha / 2)

# aggregator
box(40.0, ya, 10.6, ha, "#F3E6F1", P["violet"], "Aggregator $f$")
for r, t in enumerate(["plurality vote", "competence weights", "Dawid–Skene", "stacked logistic"]):
    ax.text(40.5, 20.6 - 1.45 * r, "• " + t, fontsize=7, va="center")
ax.text(45.3, 14.4, "fit on calibration split", ha="center", fontsize=7, style="italic", color=P["neutral_dark"])
arrow(50.8, 52.9, ya + ha / 2)

# output
box(53.1, ya, 9.4, ha, "white", P["red_strong"], "Answer $f(S,q)$")
chip(56.6, 19.6, "B", False, size=2.1)
mark(59.0, 19.6, False, fs=11)
ax.text(57.8, 16.9, "C was in the\nensemble but\nlost the vote", ha="center", va="center", fontsize=7,
        color=P["red_strong"], linespacing=1.15)
ax.text(57.8, 14.4, "→ suppressed", ha="center", fontsize=7, fontweight="bold", color=P["red_strong"])

# ---------------- (b) error taxonomy ----------------
yb, hb = 0.4, 10.6
ax.text(0.2, 12.4, "b", fontsize=10, fontweight="bold", va="top")
box(1.0, yb, 12.6, hb, "white", P["ink"], "Ensemble error", tcolor=P["ink"])
ax.text(7.3, 7.9, r"$1-\mathrm{acc}$", ha="center", fontsize=7.5)
ax.text(7.3, 6.3, r"$=\ P(\mathrm{all\ of\ }S\ \mathrm{wrong})$", ha="center", fontsize=7, color=P["blue_secondary"])
ax.text(7.3, 4.6, r"$+\ P(\mathrm{some\ right},\ f\ \mathrm{wrong})$", ha="center", fontsize=7,
        color=P["red_strong"])
ax.text(7.3, 2.4, "split on held-out questions,\noverall and per group", ha="center", va="center",
        fontsize=7, style="italic", color=P["neutral_dark"], linespacing=1.1)

cases = [  # title, colour, fill, chips, outcome text
    ("Unavailable", P["blue_secondary"], P["blue_light"], [("B", 0), ("B", 0), ("D", 0), ("B", 0)], "no member right"),
    ("Outvoted", P["red_strong"], P["red_1"], [("B", 0), ("B", 0), ("C", 1), ("B", 0)], "shared wrong\nanswer wins"),
    ("Fragmented", "#A2433F", "#FBE7E5", [("$p_1$", 1), ("$p_2$", 1), ("w", 0), ("w", 0)], "right programs\ndiffer as strings"),
    ("Tie lost", "#A2433F", "#FDF1EF", [("C", 1), ("C", 1), ("B", 0), ("B", 0)], "tie broken\nthe wrong way"),
]
cw, x0 = 9.3, 14.6
for i, (title, ec, fc, chips, note) in enumerate(cases):
    x = x0 + i * (cw + 0.5)
    box(x, yb, cw, hb - 1.7 if i else hb, fc, ec, title)
    for j, (lab, ok) in enumerate(chips):
        chip(x + 1.65 + 2.0 * j, 6.2, lab, bool(ok), size=1.6)
    winner = "w" if title == "Fragmented" else "B"
    ax.text(x + cw / 2 - 1.1, 3.75, "→", ha="center", va="center", fontsize=8, **SYM)
    chip(x + cw / 2 + 0.4, 3.75, winner, False, size=1.5)
    mark(x + cw / 2 + 2.0, 3.75, False)
    ax.text(x + cw / 2, 1.7, note, ha="center", va="center", fontsize=7, color=P["neutral_dark"], linespacing=1.1)
# bracket over the suppressed cases
bx0, bx1, by = x0 + cw + 0.5, x0 + 4 * cw + 1.5, 10.0
ax.plot([bx0, bx0, bx1, bx1], [by - 0.5, by, by, by - 0.5], color=P["red_strong"], lw=0.9)
ax.text((bx0 + bx1) / 2, by + 0.25, "suppressed: some member right, aggregate wrong", ha="center", va="bottom",
        fontsize=7, fontweight="bold", color=P["red_strong"])
ax.text(x0 + cw / 2, by + 0.25, "", fontsize=1)

# callout (Dispersion-style tinted box) with the headline number, read from the summaries
shares = [100 * load(f"e08_summary{s}.json")["table"]["8"]["topk_accuracy"]["plurality"]["dec_suppression_share_of_error"]
          for s, _ in POOLS]
cx = x0 + 4 * (cw + 0.5) + 0.1
box(cx, yb, W - cx - 0.4, hb, P["red_1"], P["red_strong"], lw=1.1)
ax.text(cx + (W - cx - 0.4) / 2, 5.7,
        f"At $k$=8,\nsuppression is\n{min(shares):.0f}–{max(shares):.0f}% of\nplurality error\nin all 3 pools",
        ha="center", va="center", fontsize=7, color=P["red_strong"], fontweight="bold", linespacing=1.2)
finalize_figure(fig, "fig1_schematic", pad=0.01)
