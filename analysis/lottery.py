"""A "best of N noisy draws" model of the public and private leaderboards.

Each team has a true level mu, in tasks solved out of 58. Every submission is one
noisy draw, round(N(mu, sigma)), clipped to [0, 58]. The public leaderboard shows the
best of the team's n draws. The private leaderboard scores the two selected finals on
other tasks, so it shows the best of min(n, 2) fresh draws, shifted by delta (the
private half can be a little harder or easier than the public half).

The field's distribution of mu is not assumed: it is estimated non-parametrically
(NPMLE on a grid, fitted by EM), separately for each group of teams with a similar
number of submissions, from PUBLIC scores only. The private scores are then predicted
from each team's public score and submission count, and compared with what happened.

Displayed scores are k/58 truncated to two decimals (0.17 = 10 tasks, 0.20 = 12).
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np
from scipy.stats import norm

N_TASKS = 58
DATA = Path(__file__).resolve().parent.parent / "data"
MU_GRID = np.arange(-3.0, 24.0001, 0.1)

# Groups of teams by number of submissions (inclusive bounds).
N_BINS = [(1, 1), (2, 2), (3, 3), (4, 5), (6, 8), (9, 12), (13, 20), (21, 40), (41, 999)]


def score_to_tasks(score: float) -> int:
    """Invert the display rule: the k such that trunc(100 * k / 58) / 100 == score."""
    hits = [k for k in range(N_TASKS + 1)
            if math.floor(k / N_TASKS * 100 + 1e-9) == round(score * 100)]
    if len(hits) != 1:
        raise ValueError(f"score {score} does not map to a single task count")
    return hits[0]


def load_leaderboard(path: Path = DATA / "leaderboard_final.csv") -> list[dict]:
    rows = []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({
                "public_rank": int(r["public_rank"]),
                "private_rank": int(r["private_rank"]),
                "public": float(r["public_score"]),
                "private": float(r["private_score"]),
                "k_pub": score_to_tasks(float(r["public_score"])),
                "k_pri": score_to_tasks(float(r["private_score"])),
                "n": int(r["n_submissions"]),
                "highlight": r["highlight"],
            })
    return rows


def draw_cdf(mu: np.ndarray, sigma: float) -> np.ndarray:
    """F[i, k] = P(one draw <= k | mu_i), k = 0..58, for a rounded, clipped normal."""
    k = np.arange(N_TASKS + 1)
    F = norm.cdf((k[None, :] + 0.5 - mu[:, None]) / sigma)
    F[:, -1] = 1.0
    return F


def max_pmf(F: np.ndarray, n: int) -> np.ndarray:
    """P(best of n draws == k | mu_i), shape (len(mu), 59)."""
    Fn = F ** n
    prev = np.concatenate([np.zeros((F.shape[0], 1)), Fn[:, :-1]], axis=1)
    return Fn - prev


def npmle(lik: np.ndarray, counts: np.ndarray, iters: int = 3000) -> np.ndarray:
    """Mixing weights over MU_GRID maximising sum(counts * log(lik @ w)), by EM."""
    w = np.full(lik.shape[1], 1.0 / lik.shape[1])
    total = counts.sum()
    for _ in range(iters):
        p = lik @ w
        w = w * ((counts / np.maximum(p, 1e-300)) @ lik) / total
    return w


def fit_group(teams: list[dict], sigma: float) -> np.ndarray:
    """NPMLE of mu for one group of teams, from public scores only."""
    F = draw_cdf(MU_GRID, sigma)
    keys = sorted({(t["n"], t["k_pub"]) for t in teams})
    index = {key: i for i, key in enumerate(keys)}
    counts = np.zeros(len(keys))
    for t in teams:
        counts[index[(t["n"], t["k_pub"])]] += 1
    cache: dict[int, np.ndarray] = {}
    lik = np.zeros((len(keys), len(MU_GRID)))
    for i, (n, k) in enumerate(keys):
        if n not in cache:
            cache[n] = max_pmf(F, n)
        lik[i] = cache[n][:, k]
    return npmle(lik, counts)


def predict_private(teams: list[dict], sigma: float, delta: float,
                    weights: np.ndarray) -> dict:
    """Posterior-predictive private outcome for each team in a group.

    Returns expected share of teams at >= 12 tasks (0.20), expected mean private
    tasks, and the summed log-likelihood of the observed private scores.
    """
    F_pub = draw_cdf(MU_GRID, sigma)
    F_pri = draw_cdf(MU_GRID + delta, sigma)
    share12, mean_k, loglik = [], [], 0.0
    for t in teams:
        post = weights * max_pmf(F_pub, t["n"])[:, t["k_pub"]]
        post = post / post.sum()
        pmf = post @ max_pmf(F_pri, min(t["n"], 2))
        share12.append(pmf[12:].sum())
        mean_k.append(float(pmf @ np.arange(N_TASKS + 1)))
        loglik += math.log(max(pmf[t["k_pri"]], 1e-300))
    return {"share12": float(np.mean(share12)), "mean_k": float(np.mean(mean_k)),
            "loglik": loglik}


def group_teams(rows: list[dict]) -> list[tuple[tuple[int, int], list[dict]]]:
    return [((a, b), [r for r in rows if a <= r["n"] <= b]) for a, b in N_BINS]


def estimate_delta(rows: list[dict], sigma: float) -> float:
    """Shift of the private half, from single-submission teams only (no max effect)."""
    singles = [r for r in rows if r["n"] == 1]
    w = fit_group(singles, sigma)
    best = None
    for delta in np.arange(-2.0, 1.0001, 0.05):
        ll = predict_private(singles, sigma, float(delta), w)["loglik"]
        if best is None or ll > best[0]:
            best = (ll, float(delta))
    return best[1]


def run(sigma: float, rows: list[dict] | None = None) -> dict:
    """Fit every group on public scores, predict private scores, compare."""
    rows = rows if rows is not None else load_leaderboard()
    delta = estimate_delta(rows, sigma)
    F_pub = draw_cdf(MU_GRID, sigma)
    out, total_ll = [], 0.0
    for (a, b), teams in group_teams(rows):
        w = fit_group(teams, sigma)
        pred = predict_private(teams, sigma, delta, w)
        pub_share_model = float(np.mean([w @ max_pmf(F_pub, t["n"])[:, 12:].sum(axis=1)
                                         for t in teams]))
        total_ll += pred["loglik"]
        out.append({
            "n_min": a, "n_max": b, "teams": len(teams),
            "public_share_ge_020_observed": np.mean([t["k_pub"] >= 12 for t in teams]),
            "public_share_ge_020_model": pub_share_model,
            "private_share_ge_020_observed": np.mean([t["k_pri"] >= 12 for t in teams]),
            "private_share_ge_020_predicted": pred["share12"],
            "public_mean_tasks_observed": np.mean([t["k_pub"] for t in teams]),
            "private_mean_tasks_observed": np.mean([t["k_pri"] for t in teams]),
            "private_mean_tasks_predicted": pred["mean_k"],
        })
    return {"sigma": sigma, "delta": delta, "private_loglik": total_ll, "groups": out}


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == "__main__":
    # Scan the per-draw noise sigma; keep the value under which the PUBLIC-only fit
    # best predicts the observed PRIVATE scores. Takes a few minutes.
    rows = load_leaderboard()
    scan, results = [], {}
    for sigma in np.round(np.arange(1.0, 2.0001, 0.1), 2):
        res = run(float(sigma), rows)
        results[float(sigma)] = res
        scan.append({"sigma": float(sigma), "delta": res["delta"],
                     "private_loglik": res["private_loglik"]})
        print(f"sigma {sigma:.2f}  delta {res['delta']:+.2f}  private log-lik {res['private_loglik']:.1f}")
    best = max(scan, key=lambda r: r["private_loglik"])
    write_csv(DATA / "derived" / "lottery_sigma_scan.csv", scan)
    groups = [dict(g, sigma=best["sigma"], delta=best["delta"]) for g in results[best["sigma"]]["groups"]]
    write_csv(DATA / "derived" / "lottery_by_group.csv", groups)
    print("best sigma", best)
    for g in groups:
        print(g)
