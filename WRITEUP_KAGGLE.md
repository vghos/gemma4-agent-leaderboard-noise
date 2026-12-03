# Two identical finals, and what a noisy leaderboard was worth

*Google - The Gemma 4 Developer Agent Competition. Final result: 0.17 private, 965th of 7,238 teams, up from 3,390th on the public board.*

Both of my final submissions scored exactly the same on the public and private leaderboards: 0.17 and 0.17, then 0.15 and 0.15. That would make a nice story about a reliable pipeline. It isn't one, and why it isn't is the most useful thing I learned in this competition.

## One run, read twice

My entry was an ordinary agent: Gemma 4 31B, a public 40-call configuration (credited in the repository), a prompt and budget rules. I treated every score as a measurement.

The public board scored 58 tasks, displayed as tasks solved over 58 and truncated to two decimals: 0.17 is 10 tasks, 0.15 is 9. Each submission is a single run of the agent, scored on two disjoint halves of the test set. Same agent on both halves, so what moves is noise.

Before the end I worked with σ ≈ 1.56 tasks per pass, from a public census of identical resubmissions by another participant. It also matches my bench: over three runs on 55 tasks, about ten tasks flipped between solved and unsolved, and ten coin flips give a standard deviation of about 1.6. Under that model, the two halves of one run should disagree with a standard deviation of √2 × 1.56 ≈ 2.2 tasks.

Then the private scores came out. Over my 12 submissions, private minus public averaged +0.08 task, with a standard deviation of 1.93 tasks. That implies σ ≈ 1.36 per pass, with a 95% interval of 0.97 to 2.32 that contains 1.56. The model predicted the size of the disagreement before I could see it. That is the real result.

The identical finals are not. Under the model (σ from 1.3 to 1.56), one run lands on the diagonal 18 to 21% of the time, so two ties in a row is a 1-in-22 to 1-in-31 event. At my own observed rate (4 ties in 12 runs) it is about 1 in 9. Either way it is luck, and it says nothing about my pipeline.

![My 12 submissions, public half against private half](https://raw.githubusercontent.com/vghos/gemma4-agent-leaderboard-noise/main/figures/fig_a_my_submissions.png)

## The public board kept the best of many draws

Kaggle shows a team's best public score. If one pass varies by 1.4 to 1.56 tasks, the best of N passes drifts upward on noise alone: about +0.8 task for the best of 2, +1.6 to +1.8 for 5, and +2.6 to +2.9 for 21. Twenty-one is the median submission count of the 989 teams that showed 0.20 or more in public.

The final board shows it. The share of teams at 0.20+ in public climbs from 0.2% among single-submission teams to 64% among teams with 41 or more. In private, no group gets above 1.1%. Of the 989 public 0.20+ teams, 11 stayed there. The rank correlation between the boards is 0.66 over all teams and 0.09 within the public top 2,000.

![Share of teams at 0.20 or more, by number of submissions](https://raw.githubusercontent.com/vghos/gemma4-agent-leaderboard-noise/main/figures/fig_b_lottery.png)

I fitted the simplest model I could defend. Each team has a true level; each submission draws a rounded normal around it; the public shows the best draw; the private shows the better of two finals on other tasks. Fitted on public scores only, it predicts the private share at 0.20+ within 1.6 points in every group. Choosing σ by the private likelihood gives 1.4 tasks, a third estimate next to 1.56 and 1.36.

![Mean private score by public score](https://raw.githubusercontent.com/vghos/gemma4-agent-leaderboard-noise/main/figures/fig_c_regression.png)

## I didn't climb; the board settled

My score did not move (10 tasks in public, 10 in private); the field came down to me. In private, 305 teams finished above 0.17 and 979 sat at exactly 0.17, ranks 306 to 1,284, ordered by submission time. Bronze stopped at rank 723, inside that block. I was 660th of the 979. Every 0.17 team that took bronze had submitted its scoring run before my first submission of the competition.

## How I picked the finals

On 30 November, before any private score existed, I wrote the rule down. Pick the configuration by its level over all its passes, not by its best pass. Within it, take the oldest passes, because ties go to the earliest. Submit nothing new on the last day. Do not spend a final on the separate small-model prize. That gave the 40-call configuration at 8 minutes per task, with passes of 10 and 9 tasks. My estimate that day was a 19% chance of bronze, between 5 and 61% depending on assumptions. It did not happen.

Three runs of that family showed 0.15 in public: the 8-minute configuration and two 6-minute variants. In private they scored 0.15, 0.08 and 0.13. The public could not tell them apart; the configuration rule kept the one that held. Across their runs, the 8-minute version scored 10 and 9 in private; the plain 6-minute version, 8 and 8. These gaps are about two standard deviations at most: an illustration, not proof.

The honest part: picking my two best public scores would also have kept the 10/10 run, and the private board takes the better final. My score would have been the same, so the rule's value does not show in my own result. The date did matter inside the tie block: the 319 teams ranked behind me at 0.17 had all submitted later than my 19 November run.

## The design I dropped on a noisy draw

In mid-November I tried a multi-agent design: a root agent, a context-pack skill, a writer and a verifier. On my bench it beat the baseline, 11 and 11 solved against 7 and 10 on 25 hard tasks. My rule, written before submitting, said 0.10 or less in public meant the design was broken on the grader. It scored 0.08, a second version 0.06, and I dropped the family.

The private half says version 1 solved 9 tasks, my baseline's level. It was probably not broken, just not better. Version 2 really was weak (3 private). About a week later I wrote in my log that a submission selects nothing: it detects breakdowns and measures a level. A 5 from an agent at level 8 or 9 is roughly a two-sigma draw, and I read it as a breakdown. My hard bench set, built from the baseline's failures, may also have flattered it. A bench should reproduce the orderings you already know before you trust it on new ones.

The repository logs what else failed: no thinking, the small model, a steering vector, a LoRA I never trained, and a night of benchmarks that never ran because my PC went to sleep.

## The first place

For the first half of November I treated the leader's 0.29 (17 of 58) as a method I was missing, until it vanished from the board. It was a scoring flaw, closed on 18 November according to the team that found it. That team won the competition with an entry that, by its authors' own account, made tests pass without fixing the bugs. [Their writeup](https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/by-yurnero-alehandreus-conor) is worth reading on the integrity of SWE benchmarks. Mine is about entries that did fix bugs, and what the board could and could not tell apart among them.

## What I'd change in the evaluation

With σ between 1.4 and 1.56 tasks per pass on 58 tasks, two single passes of the same agent differ by 2.0 to 2.2 tasks (one standard deviation), so a 95% interval on a difference is about ±4 tasks, or ±0.07 on the displayed score. At the 5% level with 80% power, one pass each detects a true gap of 5.5 to 6.2 tasks; ten passes each, 1.8 to 2.0. Separating a one-task gap takes 31 to 39 passes each, or a single pass on roughly 1,800 to 2,300 tasks.

I would show each team's mean (or latest) score rather than its best, run a fixed reference agent several times and publish its spread, and keep scoring two finals on held-out tasks, where the best of two adds less than one task of noise.

## How this was built

I did this work with AI coding agents (Claude) under my direction: I set the goals and the rules each submission had to pass, approved the decisions and chose the finals.

Code, aggregate data, figures and the full experiment log: [github.com/vghos/gemma4-agent-leaderboard-noise](https://github.com/vghos/gemma4-agent-leaderboard-noise).
