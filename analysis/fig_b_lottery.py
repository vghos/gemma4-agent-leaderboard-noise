"""Figure B: the public leaderboard as a lottery.

Share of teams at 0.20 or more (12+ tasks of 58), by number of submissions, on the
public and on the private leaderboard, with the private share predicted from public
scores alone by the best-of-N model (analysis/lottery.py; run it first to refresh
data/derived/lottery_by_group.csv).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv

import style

style.setup()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

with open(style.DATA / "derived" / "lottery_by_group.csv", encoding="utf-8") as f:
    groups = list(csv.DictReader(f))

labels = []
for g in groups:
    a, b = int(g["n_min"]), int(g["n_max"])
    labels.append(str(a) if a == b else (f"{a}+" if b >= 999 else f"{a}–{b}"))
x = list(range(len(groups)))
pub = [100 * float(g["public_share_ge_020_observed"]) for g in groups]
pri = [100 * float(g["private_share_ge_020_observed"]) for g in groups]
pri_hat = [100 * float(g["private_share_ge_020_predicted"]) for g in groups]
teams = [int(g["teams"]) for g in groups]
sigma = float(groups[0]["sigma"])

fig, ax = plt.subplots(figsize=(9.2, 5.0))
fig.subplots_adjust(left=0.09, right=0.97, top=0.8, bottom=0.2)

ax.plot(x, pub, color=style.BLUE, lw=2, marker="o", ms=7, mec=style.SURFACE, mew=1.5, zorder=3)
ax.plot(x, pri_hat, color=style.ORANGE, lw=2, ls=(0, (4, 3)), zorder=2)
ax.plot(x, pri, color=style.ORANGE, lw=0, marker="o", ms=7, mec=style.SURFACE, mew=1.5, zorder=4)

ax.annotate(f"{pub[-1]:.0f}% of teams with 41+\nsubmissions show 0.20+", (x[-1], pub[-1]),
            xytext=(x[-1] - 0.35, pub[-1] + 1), ha="right", va="center", fontsize=8.5,
            color=style.INK)
ax.text(x[-2] + 0.05, 4.5, f"private leaderboard: at most {max(pri):.1f}%\nin any group",
        ha="center", va="bottom", fontsize=8.5, color=style.INK)

ax.set_xticks(x)
ax.set_xticklabels([f"{l}\n{t:,} teams" for l, t in zip(labels, teams)], fontsize=8.5)
ax.set_xlabel("submissions made by the team", labelpad=6)
ax.set_ylabel("share of teams scoring 0.20 or more")
ax.set_ylim(-2, 70)
ax.set_yticks([0, 10, 20, 30, 40, 50, 60, 70])
ax.set_yticklabels([f"{v}%" for v in [0, 10, 20, 30, 40, 50, 60, 70]])
ax.grid(axis="x", visible=False)

handles = [
    Line2D([], [], color=style.BLUE, lw=2, marker="o", ms=7, mec=style.SURFACE, label="public leaderboard"),
    Line2D([], [], color=style.ORANGE, lw=0, marker="o", ms=7, mec=style.SURFACE, label="private leaderboard"),
    Line2D([], [], color=style.ORANGE, lw=2, ls=(0, (4, 3)),
           label=f"private, predicted from public scores only (best-of-N model, σ = {sigma:.1f})"),
]
fig.legend(handles=handles, loc="lower left", ncol=3, bbox_to_anchor=(0.06, 0.005),
           handletextpad=0.4, columnspacing=1.4)
style.title(fig, "Share of teams scoring 0.20 or more, by number of submissions",
            "The public leaderboard keeps each team's best submission; "
            "the private leaderboard keeps the better of two chosen finals, scored on other tasks.")
style.save(fig, "fig_b_lottery")
