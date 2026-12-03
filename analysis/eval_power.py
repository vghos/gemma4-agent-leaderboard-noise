"""What the leaderboard could and could not separate, from the per-pass noise.

Two noise levels: the one fitted on the final leaderboard (best sigma in
data/derived/lottery_sigma_scan.csv; run lottery.py first) and 1.56, the value I used
before the end. Writes data/derived/eval_power.csv.

Assumptions, stated once: one pass is one run of an agent on the 58 public tasks;
its score varies from run to run with standard deviation sigma (in tasks), the same
for every configuration; passes are independent; normal approximation. For the
"more tasks" line, the noise per task is assumed to stay the same, so sigma grows
with the square root of the number of tasks.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv
import math

import numpy as np
from scipy import integrate
from scipy.stats import norm

import lottery

with open(lottery.DATA / "derived" / "lottery_sigma_scan.csv", encoding="utf-8") as f:
    best = max(csv.DictReader(f), key=lambda r: float(r["private_loglik"]))
SIGMAS = [float(best["sigma"]), 1.56]
N = lottery.N_TASKS
z = norm.ppf(0.975) + norm.ppf(0.80)  # two-sided 5 %, power 80 %


def expected_max(n: int) -> float:
    """E[max of n iid standard normals]."""
    if n == 1:
        return 0.0
    f = lambda x: x * n * norm.pdf(x) * norm.cdf(x) ** (n - 1)  # noqa: E731
    return integrate.quad(f, -10, 10)[0]


rows = lottery.load_leaderboard()
n_at_020 = int(np.median([r["n"] for r in rows if r["k_pub"] >= 12]))


def quantities(sigma: float) -> list[tuple[str, float]]:
    out = [
        ("sigma_tasks_per_pass", sigma),
        ("sigma_score_per_pass", sigma / N),
        ("sd_difference_two_single_passes_tasks", math.sqrt(2) * sigma),
        ("ci95_halfwidth_difference_two_single_passes_tasks",
         norm.ppf(0.975) * math.sqrt(2) * sigma),
    ]
    for k in (1, 2, 3, 5, 10):
        out.append((f"min_detectable_difference_tasks_{k}_passes_each",
                    z * sigma * math.sqrt(2 / k)))
    passes = math.ceil(2 * (z * sigma) ** 2)
    out.append(("passes_each_to_detect_1_task", passes))
    out.append(("tasks_in_one_pass_to_detect_1_task_in_58", passes * N))
    for n in (2, 5, 10, n_at_020, 40):
        out.append((f"expected_best_of_{n}_inflation_tasks", sigma * expected_max(n)))
    out.append(("median_submissions_of_public_020_teams", n_at_020))
    return out


table = [quantities(s) for s in SIGMAS]
path = lottery.DATA / "derived" / "eval_power.csv"
with open(path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["quantity"] + [f"sigma_{s}" for s in SIGMAS])
    for i, (name, _) in enumerate(table[0]):
        vals = [t[i][1] for t in table]
        w.writerow([name] + [round(v, 3) if isinstance(v, float) else v for v in vals])
        print(f"{name:52s}" + "".join(f"{v:10.3f}" if isinstance(v, float) else f"{v:10d}"
                                      for v in vals))
