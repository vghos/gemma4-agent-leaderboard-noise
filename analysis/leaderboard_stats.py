"""Plain numbers about the final leaderboards quoted in the text (no figure).

Reads data/leaderboard_final.csv. Prints rank retention in the bronze-size zone,
rank correlations, and the share of public 0.20+ teams that held 0.20+ in private.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.stats import spearmanr

import lottery

BRONZE = 723  # last bronze-medal rank on the final private leaderboard

rows = lottery.load_leaderboard()
pub = np.array([r["public_rank"] for r in rows])
pri = np.array([r["private_rank"] for r in rows])
k_pub = np.array([r["k_pub"] for r in rows])
k_pri = np.array([r["k_pri"] for r in rows])

print(f"teams: {len(rows)}")
print(f"public top {BRONZE} still in private top {BRONZE}: {int(np.sum(pri[pub <= BRONZE] <= BRONZE))}")
print(f"median private rank of the public top {BRONZE}: {int(np.median(pri[pub <= BRONZE]))}")
print(f"worst public rank inside the private top {BRONZE}: {int(pub[pri <= BRONZE].max())}")
print(f"Spearman(public rank, private rank), all teams: {spearmanr(pub, pri).statistic:.2f}")
top = pub <= 2000
print(f"Spearman, public top 2,000: {spearmanr(pub[top], pri[top]).statistic:.2f}")
print(f"teams at 0.20+ in public: {int(np.sum(k_pub >= 12))}; of them at 0.20+ in private: "
      f"{int(np.sum((k_pub >= 12) & (k_pri >= 12)))}")
print(f"teams at 0.20+ in private: {int(np.sum(k_pri >= 12))}")
tied = pri[k_pri == 10]
print(f"private 0.17 (10 tasks): {len(tied)} teams, ranks {tied.min()} to {tied.max()}")
print(f"teams at 0.18+ in private: {int(np.sum(k_pri >= 11))}")
for r in rows:
    if r["highlight"]:
        print(r["highlight"], {k: r[k] for k in ("public_rank", "private_rank", "public", "private", "n")})
