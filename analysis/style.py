"""Shared chart style: one palette, hairline chrome, text in text inks only."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIGURES = ROOT / "figures"

# Categorical slots, fixed order (validated: all-pairs CVD separation >= 12.6 for 3 slots).
BLUE = "#257de0"
ORANGE = "#f47230"
AQUA = "#00b894"
# Chrome and ink.
INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
MUTED = "#c2c2c2"
SURFACE = "#ffffff"
# Sequential blue ramp (light -> dark), for magnitude only.
BLUE_RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]


def setup() -> None:
    plt.rcParams.update({
        "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"],
        "font.size": 10,
        "text.color": INK,
        "axes.labelcolor": INK_2,
        "axes.edgecolor": AXIS,
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "grid.linestyle": "-",
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "legend.frameon": False,
        "legend.fontsize": 9,
        "svg.fonttype": "none",
    })


def title(fig, main: str, sub: str | None = None) -> None:
    """Left-aligned title and subtitle above the plot area."""
    fig.text(0.02, 0.975, main, ha="left", va="top", fontsize=13, weight="semibold", color=INK)
    if sub:
        fig.text(0.02, 0.925, sub, ha="left", va="top", fontsize=9.5, color=INK_2)


def note(fig, text: str) -> None:
    fig.text(0.02, 0.015, text, ha="left", va="bottom", fontsize=8, color=INK_2)


def save(fig, name: str) -> None:
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / f"{name}.png", dpi=220)
    fig.savefig(FIGURES / f"{name}.svg")
    plt.close(fig)
    print("wrote", FIGURES / f"{name}.png")
