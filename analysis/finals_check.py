"""My two finals scored the same on both halves. How surprising is that, and what did
the private reveal say about the noise model?

Reads data/my_submissions.csv and data/leaderboard_final.csv.
Writes data/derived/finals_check.csv.

Model, stated once: a run scores round(N(mu, sigma)) tasks on each half, the two halves
independently, at the same level mu (my own runs show a mean gap of +0.08 task, so I
assume no level shift between halves for my agents). sigma = 1.56 is the value fixed
before the private scores were revealed (census of identical resubmissions); 1.3 and
1.4 bracket the value fitted afterwards on the whole leaderboard (lottery.py).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv
import math

import numpy as np
from scipy.stats import chi2, norm

import lottery

subs = list(csv.DictReader(open(lottery.DATA / "my_submissions.csv", encoding="utf-8")))
pub = np.array([lottery.score_to_tasks(float(s["public_score"])) for s in subs])
pri = np.array([lottery.score_to_tasks(float(s["private_score"])) for s in subs])
gap = pri - pub
n = len(gap)
sd = float(gap.std(ddof=1))
lo, hi = (math.sqrt((n - 1) * sd**2 / chi2.ppf(q, n - 1)) for q in (0.975, 0.025))


def p_equal(sigma: float) -> float:
    """P(two independent rounded draws at the same level are equal), averaged over the
    fractional part of the level."""
    ks = np.arange(-20, 21)
    out = []
    for frac in np.linspace(0, 1, 200, endpoint=False):
        p = norm.cdf((ks + 0.5 - frac) / sigma) - norm.cdf((ks - 0.5 - frac) / sigma)
        out.append(float((p**2).sum()))
    return float(np.mean(out))


rows = [
    ("submissions", n),
    ("mean_gap_private_minus_public_tasks", float(gap.mean())),
    ("sd_gap_tasks", sd),
    ("sd_gap_95ci_low", lo),
    ("sd_gap_95ci_high", hi),
    ("implied_sigma_per_pass", sd / math.sqrt(2)),
    ("implied_sigma_95ci_low", lo / math.sqrt(2)),
    ("implied_sigma_95ci_high", hi / math.sqrt(2)),
    ("predicted_sd_gap_sigma_1.56", math.sqrt(2) * 1.56),
    ("submissions_with_equal_halves", int((gap == 0).sum())),
    ("submissions_with_abs_gap_ge_4", int((abs(gap) >= 4).sum())),
]
for s in (1.3, 1.4, 1.56):
    p = p_equal(s)
    rows.append((f"p_one_run_equal_halves_sigma_{s}", p))
    rows.append((f"p_both_finals_equal_sigma_{s}", p * p))
    rows.append((f"one_in_n_both_finals_equal_sigma_{s}", 1 / (p * p)))
    pd = 2 * norm.cdf(-3.5 / (math.sqrt(2) * s))
    rows.append((f"expected_runs_with_abs_gap_ge_4_of_12_sigma_{s}", 12 * pd))
freq = float((gap == 0).mean())
rows.append(("one_in_n_both_finals_equal_observed_frequency", 1 / freq**2))

# The 0.17 tie block on the private leaderboard (ties go to the earlier submission).
lb = lottery.load_leaderboard()
above = sum(1 for r in lb if r["k_pri"] > 10)
block = sorted((r for r in lb if r["k_pri"] == 10), key=lambda r: r["private_rank"])
me = next(r for r in lb if r["highlight"] == "me")
rows += [
    ("private_teams_above_017", above),
    ("private_teams_at_017", len(block)),
    ("private_017_block_first_rank", block[0]["private_rank"]),
    ("private_017_block_last_rank", block[-1]["private_rank"]),
    ("my_private_rank", me["private_rank"]),
    ("my_place_in_017_block", me["private_rank"] - above),
    ("bronze_last_rank", 723),
    ("teams_at_017_with_bronze", 723 - above),
]

with open(lottery.DATA / "derived" / "finals_check.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["quantity", "value"])
    for k, v in rows:
        w.writerow([k, round(v, 4) if isinstance(v, float) else v])
for k, v in rows:
    print(f"{k:52s} {v:.4f}" if isinstance(v, float) else f"{k:52s} {v}")
