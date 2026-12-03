"""Figure E: how the agents failed.

Reads data/failure_types.csv: the 32 failed tasks of each of two agents on the same
55 bench tasks, classified from the run traces by which files the agent edited,
compared with the files the reference fix edits. Counts only; no task is named.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv

from matplotlib.patches import Patch

import style

style.setup()
import matplotlib.pyplot as plt  # noqa: E402

with open(style.DATA / "failure_types.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
labels = [r["failure_type"] for r in rows]
base = [int(r["budget_aware_base_6min"]) for r in rows]
pub = [int(r["public_40call_config"]) for r in rows]

fig, ax = plt.subplots(figsize=(9.2, 5.0))
fig.subplots_adjust(left=0.4, right=0.95, top=0.78, bottom=0.17)
h = 0.36
y = list(range(len(rows)))[::-1]
ax.barh([v + h / 2 for v in y], base, height=h, color=style.BLUE, edgecolor=style.SURFACE,
        linewidth=2, zorder=2)
ax.barh([v - h / 2 for v in y], pub, height=h, color=style.AQUA, edgecolor=style.SURFACE,
        linewidth=2, zorder=2)
for v, n1, n2 in zip(y, base, pub):
    ax.text(n1 + 0.2, v + h / 2, str(n1), va="center", fontsize=8.5, color=style.INK)
    ax.text(n2 + 0.2, v - h / 2, str(n2), va="center", fontsize=8.5, color=style.INK)
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=9)
ax.tick_params(axis="y", colors=style.INK)
ax.set_xlim(0, 13.5)
ax.set_xlabel("failed tasks, out of 32 failures per agent")
ax.grid(axis="y", visible=False)

handles = [Patch(facecolor=style.BLUE, label="Budget-Aware base, 6-minute cap"),
           Patch(facecolor=style.AQUA, label="public 40-call configuration")]
fig.legend(handles=handles, loc="lower left", ncol=2, bbox_to_anchor=(0.4, 0.005))
style.title(fig, "Half of the failures touched the right files and got the change wrong",
            "Each agent failed 32 of the same 55 bench tasks. 32 of the 64 failures edited some or all "
            "of the files the\nreference fix edits. In earlier runs the agent opened the right file "
            "in 93 to 100% of tasks.")
style.save(fig, "fig_e_failures")
