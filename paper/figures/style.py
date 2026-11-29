"""Shared house style for the paper figures.

Follows the figures4papers `scientific-figure-making` conventions (PALETTE, apply_publication_style,
finalize_figure), scaled down to ACL print sizes: figures are drawn at their final width
(COL = one column, FULL = text width) so font sizes in points are the printed sizes.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1] / "experiments"

COL, FULL = 3.03, 6.30  # inches: ACL column width, text width

PALETTE = {
    "blue_main": "#0F4D92", "blue_secondary": "#3775BA", "blue_light": "#C9DCF0",
    "green_1": "#DDF3DE", "green_2": "#AADCA9", "green_3": "#8BCF8B",
    "red_1": "#F6CFCB", "red_2": "#E9A6A1", "red_strong": "#B64342",
    "neutral": "#CFCECE", "neutral_mid": "#767676", "neutral_dark": "#4D4D4D", "ink": "#272727",
    "highlight": "#FFD700", "teal": "#42949E", "violet": "#9A4D8E",
}

# Selector colour + marker roles, shared by every figure.
SELECTORS = {
    "topk_accuracy": ("top-$k$ accuracy", PALETTE["neutral_mid"], "o"),
    "greedy_coverage": ("greedy coverage", PALETTE["teal"], "s"),
    "pairwise_diverse": ("pairwise-diverse", PALETTE["blue_main"], "D"),
    "kpes2": ("KPES-2 (minimax)", PALETTE["red_strong"], "^"),
    "kpes3": ("KPES-3", PALETTE["violet"], "v"),
    "kpes2_blend": ("KPES-2 blend", PALETTE["red_2"], "P"),
}

POOLS = [("", "HELM MMLU (79 models)"),
         ("_llmrouterbench", "LRB small (20 open)"),
         ("_llmrouterbench_flagship", "LRB flagship (12 frontier)")]


def apply_publication_style(font_size: float = 8.0) -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
        "font.size": font_size,
        "axes.titlesize": font_size + 0.5,
        "axes.labelsize": font_size,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.linewidth": 0.8,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "axes.edgecolor": PALETTE["ink"],
        "axes.labelcolor": PALETTE["ink"],
        "text.color": PALETTE["ink"],
        "xtick.color": PALETTE["ink"],
        "ytick.color": PALETTE["ink"],
        "legend.frameon": False,
        "hatch.linewidth": 0.6,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "savefig.dpi": 300,
    })


def finalize_figure(fig, name: str, pad: float = 0.02) -> None:
    """Save <name>.pdf and <name>.png next to this file."""
    for ext in ("pdf", "png"):
        fig.savefig(HERE / f"{name}.{ext}", bbox_inches="tight", pad_inches=pad,
                    dpi=300, facecolor="white")
    plt.close(fig)
    print("wrote", HERE / f"{name}.pdf")


def load(name: str) -> dict:
    with open(EXP / name) as f:
        return json.load(f)


def panel_label(ax, letter: str, x: float = -0.02, y: float = 1.02) -> None:
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=10, fontweight="bold",
            ha="right", va="bottom")
