"""Figure D: where an agent's time on one task goes.

Reads data/time_per_task.csv: seconds per task for the baseline agent (Budget-Aware
configuration, no time cap), two runs on the same 30 bench tasks, on a simulated
grader clock (decoding and prefill at single-stream rates, plus measured tool time).
Fixed per-task phases (about 34 s) are left out.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv

import style

style.setup()
import matplotlib.pyplot as plt  # noqa: E402

with open(style.DATA / "time_per_task.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
labels = [r["component"] for r in rows]
a = [float(r["run_a_seconds"]) for r in rows]
b = [float(r["run_b_seconds"]) for r in rows]
mean = [(x + y) / 2 for x, y in zip(a, b)]
total_a, total_b = sum(a), sum(b)  # 329 and 293: components are rounded; the source totals are 327 and 296

fig, ax = plt.subplots(figsize=(9.2, 4.4))
fig.subplots_adjust(left=0.4, right=0.95, top=0.76, bottom=0.12)
y = list(range(len(rows)))[::-1]
ax.barh(y, mean, height=0.56, color=style.BLUE, edgecolor=style.SURFACE, linewidth=2, zorder=2)
for yi, m, x1, x2 in zip(y, mean, a, b):
    share = 100 * (x1 / total_a + x2 / total_b) / 2
    ax.text(m + 3, yi, f"{x1:.0f} and {x2:.0f} s  ({share:.0f}%)", va="center", ha="left",
            fontsize=8.5, color=style.INK)
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=9)
ax.set_xlim(0, 210)
ax.set_xlabel("seconds per task (bar: mean of the two runs)")
ax.grid(axis="y", visible=False)
ax.tick_params(axis="y", colors=style.INK)

style.title(fig, "About half of each task's time went to thinking tokens",
            "Baseline agent, two runs on the same 30 bench tasks: 327 and 296 s per task on a "
            "simulated grader clock\n(components rounded). Tools themselves took a tenth. "
            "Fixed start-up phases per task (about 34 s) are not shown.")
style.save(fig, "fig_d_time_per_task")
