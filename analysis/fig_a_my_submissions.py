"""Figure A: my 12 submissions, public half against private half of the same run.

Reads data/my_submissions.csv. The bands are the spread of the gap between the two
halves that the noise model gave before the private scores were revealed:
gap ~ N(0, 2 sigma^2) with sigma = 1.56 tasks per pass (see analysis/finals_check.py).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv
import math
from collections import defaultdict

from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import style
from lottery import score_to_tasks

style.setup()
import matplotlib.pyplot as plt  # noqa: E402

SIGMA_BEFORE = 1.56  # fixed before the private reveal
sd_gap = math.sqrt(2) * SIGMA_BEFORE

with open(style.DATA / "my_submissions.csv", encoding="utf-8") as f:
    subs = list(csv.DictReader(f))
colors = {"Budget-Aware base": style.BLUE, "Multi-agent": style.ORANGE,
          "Public 40-call config": style.AQUA}

fig, ax = plt.subplots(figsize=(7.6, 8.0))
fig.subplots_adjust(left=0.14, right=0.97, top=0.79, bottom=0.15)

lim = (2.4, 11.6)
xs = [lim[0], lim[1]]
ax.fill_between(xs, [x - 2 * sd_gap for x in xs], [x + 2 * sd_gap for x in xs],
                color=style.GRID, alpha=0.55, lw=0, zorder=0)
ax.fill_between(xs, [x - sd_gap for x in xs], [x + sd_gap for x in xs],
                color=style.GRID, alpha=1.0, lw=0, zorder=0)
ax.plot(xs, xs, color=style.AXIS, lw=1.2, zorder=1)
ax.text(5.75, 5.6, "private = public", ha="left", va="bottom", fontsize=8, color=style.INK_2,
        rotation=45, rotation_mode="anchor")

# Dodge runs that share the same pair of scores.
cells = defaultdict(list)
for s in subs:
    k = (score_to_tasks(float(s["public_score"])), score_to_tasks(float(s["private_score"])))
    cells[k].append(s)
pos = {}
for (p, q), group in cells.items():
    for j, s in enumerate(group):
        pos[s["order"]] = (p + 0.16 * (j - (len(group) - 1) / 2), q)

for s in subs:
    x, y = pos[s["order"]]
    final = s["selected_final"] == "yes"
    ax.scatter([x], [y], s=110 if final else 70, facecolor=colors[s["family"]],
               edgecolor=style.INK if final else style.SURFACE, linewidth=2.2 if final else 1.5,
               zorder=4 if final else 3)

notes = [
    ((10, 10), (6.3, 11.0), "final 1: 10 and 10 tasks (0.17 / 0.17)"),
    ((9, 9), (9.75, 7.2), "final 2: 9 and 9\n(0.15 / 0.15)"),
    ((5, 9), (2.8, 10.2), "multi-agent, version 1:\npublic 5, private 9.\n"
                          "That public 5 helped me\ndrop the design."),
    ((4, 3), (4.6, 2.75), "multi-agent, version 2: 4 and 3"),
    ((9, 5), (9.6, 3.9), "grep variant:\npublic 9, private 5"),
]
for (px, py), (tx, ty), text in notes:
    ax.annotate(text, (px, py), xytext=(tx, ty), fontsize=8.5, color=style.INK, ha="left",
                va="center", arrowprops=dict(arrowstyle="-", color=style.INK_2, lw=0.8,
                                             shrinkA=2, shrinkB=6))

ticks = [3, 5, 7, 9, 11]
ax.set_xlim(*lim)
ax.set_ylim(*lim)
ax.set_aspect("equal")
ax.set_xticks(ticks)
ax.set_yticks(ticks)
ax.set_xticklabels([f"{k}\n{int(k / 58 * 100) / 100:.2f}" for k in ticks], fontsize=8.5)
ax.set_yticklabels([f"{k}  ({int(k / 58 * 100) / 100:.2f})" for k in ticks], fontsize=8.5)
ax.set_xlabel("public half: tasks solved out of 58 (displayed score)")
ax.set_ylabel("private half: tasks solved out of 58")

handles = [Line2D([], [], marker="o", ls="", ms=8, mfc=c, mec=style.SURFACE, label=f)
           for f, c in colors.items()]
handles += [Line2D([], [], marker="o", ls="", ms=9, mfc=style.SURFACE, mec=style.INK, mew=2,
                   label="final submission"),
            Patch(facecolor=style.GRID, alpha=1.0, label="noise model: 68% band"),
            Patch(facecolor=style.GRID, alpha=0.55, label="noise model: 95% band")]
fig.legend(handles=handles, loc="lower left", ncol=3, bbox_to_anchor=(0.03, 0.005),
           handletextpad=0.4, columnspacing=1.4)

style.title(fig, "Public vs private score of my 12 submissions",
            "Each submission is one run of the agent, scored on two disjoint halves of the test set.\n"
            "Bands: noise model fixed before the private scores came out "
            f"(σ = {SIGMA_BEFORE} tasks per run).\nStandard deviation of the public-private gap: 1.9 tasks observed, "
            f"{sd_gap:.1f} predicted.\nBoth finals landing on the diagonal is chance: about 1 in 30 under the model.")
style.save(fig, "fig_a_my_submissions")
