"""Figure C: regression to the mean, public score against private score, all teams.

Reads data/leaderboard_final.csv and the fitted noise level in
data/derived/lottery_sigma_scan.csv (run lottery.py first). The model line is the
best-of-N prediction of each team's private score from its public score and its
number of submissions, averaged by public score.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv
from collections import defaultdict

import numpy as np

import lottery
import style

style.setup()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

rows = [r for r in lottery.load_leaderboard() if r["highlight"] != "first_place"]
with open(style.DATA / "derived" / "lottery_sigma_scan.csv", encoding="utf-8") as f:
    best = max(csv.DictReader(f), key=lambda r: float(r["private_loglik"]))
sigma, delta = float(best["sigma"]), float(best["delta"])

# Model: per-group NPMLE on public scores, then each team's predicted private mean.
F_pub = lottery.draw_cdf(lottery.MU_GRID, sigma)
F_pri = lottery.draw_cdf(lottery.MU_GRID + delta, sigma)
pred = defaultdict(list)
for _, teams in lottery.group_teams(rows):
    w = lottery.fit_group(teams, sigma)
    for t in teams:
        post = w * lottery.max_pmf(F_pub, t["n"])[:, t["k_pub"]]
        pmf = (post / post.sum()) @ lottery.max_pmf(F_pri, min(t["n"], 2))
        pred[t["k_pub"]].append(float(pmf @ np.arange(lottery.N_TASKS + 1)))

obs = defaultdict(list)
for t in rows:
    obs[t["k_pub"]].append(t["k_pri"])
ks = sorted(k for k in obs if len(obs[k]) >= 20)
mean = [np.mean(obs[k]) for k in ks]
q25 = [np.percentile(obs[k], 25) for k in ks]
q75 = [np.percentile(obs[k], 75) for k in ks]
model = [np.mean(pred[k]) for k in ks]

fig, ax = plt.subplots(figsize=(8.6, 5.6))
fig.subplots_adjust(left=0.1, right=0.97, top=0.82, bottom=0.17)
ax.plot([0, 14.5], [0, 14.5], color=style.AXIS, lw=1, zorder=1)
ax.text(13.6, 14.1, "private = public", ha="right", va="bottom", fontsize=8, color=style.INK_2,
        rotation=0)
ax.vlines(ks, q25, q75, color=style.BLUE, lw=2, alpha=0.35, zorder=2)
ax.plot(ks, model, color=style.ORANGE, lw=2, ls=(0, (4, 3)), zorder=3)
ax.plot(ks, mean, color=style.BLUE, lw=0, marker="o", ms=7, mec=style.SURFACE, mew=1.5, zorder=4)

for label, kp, kq, xy, ha in [("me: 10 → 10 tasks\npublic rank 3,390 → private 965", 10, 10, (6.6, 11.6), "left")]:
    ax.scatter([kp], [kq], s=80, facecolor=style.SURFACE, edgecolor=style.INK, linewidth=1.8, zorder=5)
    ax.annotate(label, (kp, kq), xytext=xy, fontsize=8.5, color=style.INK, ha=ha,
                arrowprops=dict(arrowstyle="-", color=style.INK_2, lw=0.8, shrinkB=6))

ax.set_xlim(-0.5, 14.5)
ax.set_ylim(-0.5, 14.5)
ticks = [0, 2, 4, 6, 8, 10, 12, 14]
ax.set_xticks(ticks)
ax.set_yticks(ticks)
ax.set_xticklabels([f"{k}\n{int(k / 58 * 100) / 100:.2f}" for k in ticks], fontsize=8.5)
ax.set_yticklabels([str(k) for k in ticks])
ax.set_xlabel("public score: tasks solved out of 58 (displayed score)")
ax.set_ylabel("private score, tasks out of 58")

handles = [
    Line2D([], [], color=style.BLUE, lw=0, marker="o", ms=7, mec=style.SURFACE,
           label="observed mean (bar: middle half of teams)"),
    Line2D([], [], color=style.ORANGE, lw=2, ls=(0, (4, 3)),
           label=f"best-of-N model, from public scores only (σ = {sigma:.1f})"),
]
fig.legend(handles=handles, loc="lower left", ncol=2, bbox_to_anchor=(0.07, 0.005))
style.title(fig, "Above nine public tasks, five more bought less than one private task",
            f"Mean private score by public score, {len(rows):,} teams (the first-place entry is left out). "
            "Teams at 0.24 in public\naveraged 9 tasks in private, like teams at 0.18.")
style.save(fig, "fig_c_regression")
