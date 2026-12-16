"""Fig 1 (teaser), redrawn after the figures4papers miscellaneous schematics (VIGIL teaser, Dispersion motivation,
ImmunoStruct / RNAGenScape schematics): one concrete worked example instead of generic boxes, gradient block arrows,
small illustrated glyphs (model heads, answer chips), a light zoom cone, speech-bubble cards, bold monospace key
words, a curly brace and a tinted headline pill. (a) a question goes to five models and the vote loses the right
answer; (b) the error split it motivates. The one data number (suppression share of error at
k=8) is read from e08_summary*.json."""
import matplotlib
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
from style import FULL, PALETTE, POOLS, apply_publication_style, finalize_figure, load

apply_publication_style()
P = PALETTE
W, H, Y0 = 63.0, 34.0, 7.6                # canvas units: 1 unit = 0.1 inch (panel c, the pipeline, lives in the caption)
fig = plt.figure(figsize=(FULL, FULL * (H - Y0) / W))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(Y0, H); ax.axis("off")
MONO = dict(fontfamily="DejaVu Sans Mono")
SYM = dict(fontfamily="DejaVu Sans")
INK, ORANGE, ORANGE_L = "#222222", "#C9793F", "#FBE6D3"
BLUE, BLUE_L, RED, RED_L = P["blue_main"], P["blue_light"], P["red_strong"], P["red_1"]


def grad_poly(pts, c0, c1, a0=1.0, a1=1.0, ec=None, lw=0.0, direction="x", z=2):
    """Polygon filled with a linear colour gradient (c0 -> c1 along x or y)."""
    xs, ys = zip(*pts)
    ext = (min(xs), max(xs), min(ys), max(ys))
    n = 128
    t = np.linspace(0, 1, n)
    c0, c1 = np.array(matplotlib.colors.to_rgb(c0)), np.array(matplotlib.colors.to_rgb(c1))
    rgba = np.zeros((n, n, 4))
    ramp = t[None, :] if direction == "x" else t[::-1][:, None]
    ramp = np.broadcast_to(ramp, (n, n))
    for k in range(3):
        rgba[..., k] = c0[k] + (c1[k] - c0[k]) * ramp
    rgba[..., 3] = a0 + (a1 - a0) * ramp
    im = ax.imshow(rgba, extent=ext, origin="lower", aspect="auto", zorder=z, interpolation="bilinear")
    poly = Polygon(pts, closed=True, transform=ax.transData, fc="none", ec=ec or "none", lw=lw, zorder=z + 0.1)
    ax.add_patch(poly)
    im.set_clip_path(poly)
    ax.set_xlim(0, W); ax.set_ylim(Y0, H)


def garrow(x, y, w, h, c1=BLUE_L, direction="right", ec=INK, lw=0.7):
    """Block arrow with a white-to-colour gradient (tail to head) and a thin dark outline."""
    u = [(0, .26), (.56, .26), (.56, 0), (1, .5), (.56, 1), (.56, .74), (0, .74)]
    if direction == "right":
        pts = [(x + a * w, y + b * h) for a, b in u]; d = "x"
    elif direction == "left":
        pts = [(x + (1 - a) * w, y + b * h) for a, b in u]; d = "x"; c0, c1 = c1, "white"
        grad_poly(pts, c1 if False else c0, "white", direction=d, ec=ec, lw=lw, z=3); return
    else:  # down
        pts = [(x + b * w, y + h - a * h) for a, b in u]; d = "y"
        grad_poly(pts, "white", c1, direction="y", ec=ec, lw=lw, z=3)
        return
    grad_poly(pts, "white", c1, direction=d, ec=ec, lw=lw, z=3)


def card(x, y, w, h, fc="white", ec=INK, lw=0.9, r=0.9, dashed=False, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw,
                                ls="--" if dashed else "-", zorder=z))


def chip(x, y, label, correct, size=1.7, fs=6.6):
    fc, ec, tc = (BLUE, BLUE, "white") if correct else (RED_L, RED, RED)
    ax.add_patch(FancyBboxPatch((x - size / 2, y - size / 2), size, size, boxstyle="round,pad=0,rounding_size=0.35",
                                fc=fc, ec=ec, lw=0.8, zorder=5))
    ax.text(x, y, label, ha="center", va="center", fontsize=fs, fontweight="bold", color=tc, zorder=6)


def cross(x, y, fs=9):
    ax.text(x, y, "✗", ha="center", va="center", fontsize=fs, color=RED, fontweight="bold", zorder=6, **SYM)


def robot(cx, cy, s=1.0):
    """Small model head: rounded face, two eyes, mouth, antenna (VIGIL-style glyph)."""
    w, h = 3.0 * s, 2.5 * s
    ax.plot([cx, cx], [cy + h / 2, cy + h / 2 + 0.7 * s], color=ORANGE, lw=1.0, zorder=4)
    ax.add_patch(Circle((cx, cy + h / 2 + 0.85 * s), 0.3 * s, fc=ORANGE, ec=ORANGE, zorder=4))
    for sx in (-1, 1):
        ax.add_patch(Rectangle((cx + sx * (w / 2 + 0.05) - 0.25 * s, cy - 0.45 * s), 0.5 * s, 0.9 * s, fc=ORANGE, ec=ORANGE, zorder=3))
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={0.7 * s}",
                                fc=ORANGE_L, ec=ORANGE, lw=1.1, zorder=4))
    for sx in (-1, 1):
        ax.add_patch(Circle((cx + sx * 0.62 * s, cy + 0.2 * s), 0.34 * s, fc="white", ec=ORANGE, lw=0.8, zorder=5))
        ax.add_patch(Circle((cx + sx * 0.62 * s, cy + 0.2 * s), 0.13 * s, fc=INK, ec=INK, zorder=6))
    ax.plot([cx - 0.5 * s, cx + 0.5 * s], [cy - 0.6 * s, cy - 0.6 * s], color=ORANGE, lw=0.9, zorder=5)


def pill(x, y, w, h, text, fc, tc, fs=6.8, ec="none", dashed=False, bold=True):
    card(x, y, w, h, fc=fc, ec=ec, lw=0.9, r=h / 2.2, dashed=dashed)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
            fontweight="bold" if bold else "normal", zorder=6)


# ======================= (a) worked example =======================
ax.text(0.2, H - 0.1, "a", fontsize=12, fontweight="bold", va="top")
pill(4.0, 30.6, 24.5, 2.5, "A correct answer is present but outvoted.", "#EDEDED", INK, dashed=True, ec=INK, fs=6.8)

# question card with a speech tail
card(0.6, 20.4, 11.0, 7.6, fc="white", ec=INK, lw=1.0, r=1.4)
ax.add_patch(Polygon([(2.2, 20.5), (4.4, 20.5), (2.6, 18.7)], closed=True, fc="white", ec=INK, lw=1.0, zorder=3))
ax.add_patch(Rectangle((2.25, 20.3), 2.1, 0.45, fc="white", ec="none", zorder=4))
ax.text(6.1, 24.2, "Where do\nuniversity students\nhave lunch in\nAlgeria?", ha="center", va="center",
        fontsize=5.7, linespacing=1.25, zorder=6, **MONO)
ax.text(6.1, 28.6, "question q", ha="center", va="bottom", fontsize=6.6, fontweight="bold", **MONO)

# light zoom cone from the question to the models (Dispersion / VIGIL)
grad_poly([(11.6, 28.0), (14.6, 29.9), (14.6, 18.6), (11.6, 20.4)], "#F3C9A5", "#F3C9A5", 0.75, 0.05, z=1)

# five members and their answers
xs = [17.2, 20.6, 24.0, 27.4, 30.8]
ans = ["B", "B", "C", "B", "D"]
for x, a in zip(xs, ans):
    robot(x, 26.0, 0.82)
    ax.plot([x, x], [24.5, 22.8], color="#999999", lw=0.7, zorder=3)
    chip(x, 21.8, a, a == "C", size=1.9, fs=7.2)
ax.text(24.0, 29.4, "ensemble S  (k = 5)", ha="center", va="center", fontsize=6.8, fontweight="bold", color=ORANGE, zorder=6)

# vote tally and verdict
card(14.6, 14.3, 17.4, 3.5, fc="#F7F7F7", ec=INK, lw=0.8, r=0.9)
ax.text(15.3, 16.05, "votes", fontsize=6, va="center", fontweight="bold", **MONO)
for i, (lab, n, ok) in enumerate([("B", 3, False), ("C", 1, True), ("D", 1, False)]):
    chip(20.0 + 3.8 * i, 16.05, lab, ok, size=1.5, fs=6)
    ax.text(20.0 + 3.8 * i + 1.0, 16.05, f"×{n}", fontsize=6.2, va="center", **SYM)
garrow(21.6, 17.8, 4.2, 2.2, BLUE_L, "down")
garrow(11.9, 13.5, 2.6, 3.0, "#F6CFCB", "left")
card(0.6, 10.4, 11.0, 6.2, fc="#FBE9E7", ec=RED, lw=1.0, r=1.4)
chip(3.6, 14.8, "B", False, size=1.9, fs=7.2)
cross(5.7, 14.8, 11)
ax.text(6.1, 12.2, "C was in the ensemble\nbut lost the vote", ha="center", va="center", fontsize=6.2, color=RED,
        linespacing=1.2, zorder=6)
ax.text(6.1, 9.9, "suppressed", ha="center", va="top", fontsize=6.8, fontweight="bold", color=RED, **MONO)

# ======================= (b) error split =======================
ax.text(33.2, H - 0.1, "b", fontsize=12, fontweight="bold", va="top")
pill(35.5, 30.6, 27.0, 2.5, "Unavailable = absent from the pool, or not selected.", "#E3EDF8", BLUE, fs=6.8)
shares = [100 * load(f"e08_summary{s}.json")["table"]["8"]["topk_accuracy"]["plurality"]["dec_suppression_share_of_error"]
          for s, _ in POOLS]
bx, bw, by0, bh = 34.4, 28.0, 25.6, 3.2
wu = bw * 0.40
ax.add_patch(FancyBboxPatch((bx, by0), wu - 0.15, bh, boxstyle="round,pad=0,rounding_size=0.9", fc=BLUE_L, ec=BLUE, lw=1.0, zorder=3))
ax.add_patch(FancyBboxPatch((bx + wu, by0), bw - wu, bh, boxstyle="round,pad=0,rounding_size=0.9", fc=RED_L, ec=RED, lw=1.0, zorder=3))
ax.text(bx + wu / 2, by0 + bh / 2, "unavailable", ha="center", va="center", fontsize=6.8, fontweight="bold", color=BLUE, zorder=6, **MONO)
ax.text(bx + wu + (bw - wu) / 2, by0 + bh / 2, "suppressed", ha="center", va="center", fontsize=6.8, fontweight="bold", color=RED, zorder=6, **MONO)
ax.text(bx + wu / 2, by0 - 0.35, "no member\nis right", ha="center", va="top", fontsize=5.9, color=BLUE, linespacing=1.1)
ax.text(bx + wu + (bw - wu) / 2, by0 - 0.35, "some member is right,\nthe aggregate is wrong", ha="center", va="top", fontsize=5.9, color=RED, linespacing=1.1)
ax.text(bx + bw / 2, by0 + bh + 0.5, r"$1-\mathrm{acc}\;=\;P(\mathrm{all\ wrong})\;+\;P(\mathrm{some\ right},\ f\ \mathrm{wrong})$",
        ha="center", va="bottom", fontsize=6.4, color=INK)

# three ways the right answer is lost
cases = [("outvoted", [("B", 0), ("B", 0), ("C", 1), ("B", 0)], "B", "shared wrong\nanswer wins"),
         ("fragmented", [("p1", 1), ("p2", 1), ("w", 0), ("w", 0)], "w", "right programs\ndiffer as strings"),
         ("tie lost", [("C", 1), ("C", 1), ("B", 0), ("B", 0)], "B", "tie broken\nthe wrong way")]
cw, cx0, cy, ch = 8.9, 34.4, 12.0, 8.9
x_s0, x_s1 = bx + wu + 0.4, bx + bw - 0.4
c1x, c3x = cx0 + cw / 2, cx0 + 2 * (cw + 0.65) + cw / 2
ax.plot([c1x, c3x], [by0 - 3.0, by0 - 3.0], color=RED, lw=0.9, zorder=2)
ax.plot([(x_s0 + x_s1) / 2] * 2, [by0 - 2.3, by0 - 3.0], color=RED, lw=0.9, zorder=2)   # tree from the suppressed segment
for i, (title, chips, win, note) in enumerate(cases):
    x = cx0 + i * (cw + 0.65)
    card(x, cy, cw, ch, fc="#FBEEEC", ec=RED, lw=0.9, r=1.0)
    ax.plot([x + cw / 2] * 2, [cy + ch, by0 - 3.0], color=RED, lw=0.6, zorder=1)
    ax.text(x + cw / 2, cy + ch - 0.5, title, ha="center", va="top", fontsize=6.6, fontweight="bold", color=RED, **MONO)
    for j, (lab, ok) in enumerate(chips):
        chip(x + 1.5 + 1.95 * j, cy + 5.6, lab, bool(ok), size=1.65, fs=5.8)
    ax.text(x + cw / 2 - 1.5, cy + 3.5, "→", ha="center", va="center", fontsize=8, **SYM)
    chip(x + cw / 2 + 0.2, cy + 3.5, win, False, size=1.55, fs=5.8)
    cross(x + cw / 2 + 1.9, cy + 3.5, 8)
    ax.text(x + cw / 2, cy + 1.5, note, ha="center", va="center", fontsize=5.8, color="#555555", linespacing=1.1)
# headline pill with the data number
pill(35.2, 8.8, 26.4, 2.4, f"At k = 8, suppression is {min(shares):.0f}–{max(shares):.0f}% of plurality error", "#F6CFCB", RED, fs=6.5)

finalize_figure(fig, "fig1_schematic", pad=0.01)
