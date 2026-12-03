# Where each number comes from

Three kinds of source:

- **Published here**: a file in `data/` or a script in `analysis/` that recomputes the number.
- **Journal**: my working journal (not published), cited by entry ID. Each entry holds the hypothesis, the rule written before, the result and the decision; the IDs match the first column of `EXPERIMENT_LOG.md`.
- **Bench files**: result files of my bench (not published, because they contain task identifiers), cited by path inside my private working folder.

Where two sources disagree, the most recent verified value is used and the disagreement is noted.

## Leaderboard and result

| Number | Source |
|---|---|
| 7,238 teams; my ranks 3,390 (public) and 965 (private) at 0.17 and 0.17; first place 1 and 1 at 0.25 and 0.34 | `data/leaderboard_final.csv`, captured from Kaggle's leaderboard service after the end (3 December 2026); `analysis/leaderboard_stats.py`. The `kaggle competitions leaderboard` command returns the public board even after the end, so it was not used for private ranks. |
| Bronze last rank 723; 305 teams above 0.17; 979 at 0.17 (ranks 306 to 1,284); my place 660 in the block; 418 teams at 0.17 with bronze; 319 behind me | `analysis/finals_check.py` → `data/derived/finals_check.csv` (bronze rank read from the medal field of the capture). |
| Ties at 0.17 ordered by submission time; every bronze team at 0.17 submitted its scoring run before my first submission; the 319 teams behind me submitted after my 19 November run | Raw capture (not published, it carries team identifiers): within the 0.17 block, private rank follows submission ID with no exception, and submission IDs increase with time. Last bronze submission ID is lower than my first submission's ID (9 November). |
| Score scale: k/58 truncated to two decimals (0.15 = 9, 0.17 = 10, 0.20 = 12, 0.29 = 17) | Checked on the public board of 4 November (only truncated k/58 values appear); `analysis/lottery.py`, `score_to_tasks`. |
| Public 0.20+ share by submission group (0.2% to 64%), private at most 1.1%; group sizes | `analysis/lottery.py` → `data/derived/lottery_by_group.csv`. |
| 989 teams at 0.20+ public, 11 of them at 0.20+ private; 43 teams at 0.20+ private; Spearman 0.66 overall and 0.09 in the public top 2,000; 130 of the public top 723 in the private top 723 | `analysis/leaderboard_stats.py`. On 30 November (journal F-30/11) the count at 0.20+ was 941; the final board has 989. |
| Median of 21 submissions among public 0.20+ teams | `analysis/eval_power.py` (final board). Journal F-30/11 gave the same median on the board of 30 November. |
| Mean private tasks by public tasks (9 → 8.2, 14 → 9.05); "five more public tasks bought less than one private task" | `analysis/fig_c_regression.py` (observed means; 8.17 at 9 public tasks and 9.05 at 14). |

## Noise model

| Number | Source |
|---|---|
| σ = 1.56 tasks per pass, used before the end | Journal B55 (24 November): a public census of identical resubmissions by another participant, 1.56 on 23 degrees of freedom. |
| About 10 frontier tasks; σ ≈ 1.6 from ten coin-flip tasks; ceiling 11 to 11.5 true tasks | Journal B56 (24 November; written after the computation). |
| σ = 1.4 chosen by private likelihood; 1.3 and 1.5 worse; δ = −0.8 | `analysis/lottery.py` → `data/derived/lottery_sigma_scan.csv` (grid 1.0 to 2.0, step 0.1). |
| Model predicts private 0.20+ share within 1.6 points in every group; private mean underpredicted by up to 0.5 task | `data/derived/lottery_by_group.csv` (σ = 1.4). |
| My 12 runs: gap private − public mean +0.08, standard deviation 1.93 (95% interval 1.37 to 3.27); implied σ 1.36 (0.97 to 2.32); 4 of 12 tied; P(one run tied) 18 to 21%; both finals tied 1 in 22 to 1 in 31 (σ 1.3 to 1.56), 1 in 9 at the observed rate | `analysis/finals_check.py` → `data/derived/finals_check.csv`, from `data/my_submissions.csv`. |
| Best-of-N inflation (+0.8 for 2, +1.6 to 1.8 for 5, +2.6 to 2.9 for 21); detectable differences (5.5 to 6.2 tasks for one pass each, 1.8 to 2.0 for ten); 31 to 39 passes or 1,800 to 2,300 tasks to separate one task | `analysis/eval_power.py` → `data/derived/eval_power.csv`. The best of 10 at σ = 1.56 (+2.4) and of 2 (+0.88) match the census figures quoted in journal B55. |

## My submissions

| Number | Source |
|---|---|
| All 12 public and private scores, dates, descriptions | `data/my_submissions.csv`, from my Kaggle submission list after the end. |
| Finals = submissions 7 (19 November) and 8 (24 November) | Recommended in journal F-30/11; the selection itself was made by me on Kaggle. The private board's entry for my team carries the submission ID of submission 7; submission 8 as the second final is not visible in the board and is to be confirmed on the submission page. |
| Rule for the finals written 30 November 16:30 UTC; P(bronze) 19% (5 to 61%) | Journal F-30/11. |
| Multi-agent design: bench 11 and 11 against 7 and 10 on 25 tasks; rule "0.10 or less means broken"; 0.08 then 0.06 | Journal S5, S6, B42b. |
| "About a week later I wrote that a submission selects nothing" | Journal B55 (24 November), eight days after the decision of S6 (read 16 November). |

## Bench and experiments

| Number | Source |
|---|---|
| 12 and 15 solved, 5 of 30 tasks flip; the 60-task and 3-task rule | Journal B29 (from B4 and B5). |
| G3: 14 then 10 solved against 12 then 15 for the baseline | Journal B26b and B29. |
| Compaction calls 1.4 per task, +8% output tokens | Journal B17 and A1. |
| KV 45,712 against 36,432 (environment variables) | Journal B47-fid. |
| Time per task: thinking 176 and 144 s (54% and 49%), text and tool calls 70 and 71 s, compaction 34 and 31 s, tools 32 and 31 s, prefill 17 and 16 s; totals 327 and 296 s; fixed phases 34 s | Journal B35 (bench timing breakdown); `data/time_per_task.csv`. The rounded components sum to 329 and 293 s; the totals quoted are the source's. |
| Right file opened in 93 to 100% of tasks, edited in 57 to 70%, no edit in 13 to 27%; localizer top-3 74% (dev) and 90% (bench set) | Journal B30. |
| 85% (75 of 88) of no-edit runs exhaust the call budget; edit refusals 6%; union of candidates 12.4 to 16.1; P(second attempt) 0.15 | Journal B46. |
| Failure types of two agents, 32 failures each on 55 tasks | Journal B56; `data/failure_types.csv`. |
| 73 failed final patches: 46 behaviour or message (63%), 20 collection, interface or call (27%) | Journal B70-res. |
| No thinking: 16 of 55 against 23; 15 tasks at 39 of 40 calls; output tokens −69% | Journal B53-res (the −69% compares 3,409 and 11,040 output tokens per task). |
| Thinking capped at 1,024: 13 against 13.5 solved, time −8.9% | Journal B28. |
| E4B without thinking: 6 of 55 | Journal B54-res. |
| LoRA serving: KV 36,720 → 27,936; single-stream throughput ratio 0.870, 10 streams 0.946; start-up 358 s base, 233 to 263 s with adapter | Journal B47-res. |
| Restart noise KL 0.0558, base against LoRA 0.0521, NLL +0.58% | Journal B47-ter-res. |
| Identity adapter on the grader 0.13 / 0.15 | Journal S7; `data/my_submissions.csv`. |
| Steering vector: probe AUC 0.75 or more at 61 of 120 sites, best 0.89; split-half cosine 0.867 against 0.9 | Journal B48-crit1 and B48-dec. |
| Two draws on 40 tasks: 18, 2, 2, 18 | Journal B49-div. |
| Training pilot: 11 to 12 TFLOPS against 25 to 45 predicted; cross-entropy 0.14 to 0.18 nat; about 9.7 hours of quota per epoch | Journal B49-pilote-res. |
| Teacher probe 0 of 17 | Journal B51-sonde. |
| Public 40-call configuration against my baseline on 55 tasks: 23 and 23, phi 0.701 | Journal B49-C-res. |
| Temperature 1.0 and top_k 64: 13 of 14 against 10 of 14; wall time 693 s against 670 s | Journal B73-res and B73-rat. |
| Prompt compliance: compile check 0 of 14; git diff 30 to 57% | Journal B75. |
| Bench of 28 November never ran: PC asleep at 00:05 UTC, token expired 27 November 11:51 UTC, failed renewal at 21:15 UTC | Journal entry "Banc-28/11". |
| P(podium) convex in σ (×5.5 from σ 1.56 to 2.0 at level 10) | Journal B66 (written after the computation). |

## Other

| Number | Source |
|---|---|
| Leader's 0.29 = 17 of 58, seen on 4 November | My reading notes of the public board of 4 November (not published). |
| Flaw closed on 18 November; first place made tests pass without fixing the bugs | The first-place writeup, linked in the text (their account). |
| Licences of the public notebooks (Apache 2.0) | Each notebook page, checked on 3 December 2026; see `configs/README.md`. |
