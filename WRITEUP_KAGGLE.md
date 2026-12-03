# Two identical finals, and what a noisy leaderboard was worth

*Google - The Gemma 4 Developer Agent Competition · final result 0.17, 965th of 7,238 teams on the private leaderboard (3,390th on the public leaderboard with the same score)*

Both of my final submissions scored exactly the same on the public and private leaderboards: 0.17 and 0.17, then 0.15 and 0.15. That would make a nice story about a reliable pipeline. It isn't one, and why it isn't is the most useful thing I learned in this competition.

## Summary

| | Public leaderboard | Private leaderboard |
|---|---|---|
| Best score | 0.17 (10 of 58 tasks) | 0.17 (10 of 58 tasks) |
| Rank | 3,390 of 7,238 | 965 of 7,238 |

- **Noise.** One run of the agent varies by about **1.4 to 1.6 tasks** out of 58 (standard deviation per run). A noise model fixed before the end predicted the size of the gap between my public and private scores.
- **Best-of-N.** The public leaderboard kept each team's best run. Of the **989** teams at 0.20 or more in public, **11** stayed there in private.
- **Ties.** **979** teams finished at exactly 0.17, ordered by submission time. The bronze cutoff fell inside that block.
- **The agent.** About **half** of each task's time went to thinking tokens. The agent opened the right file in **93–100%** of tasks, so most failures came at the editing step.
- **Finals.** I chose them with a rule written before any private score existed. Their identical public and private scores are chance (about **1 in 9 to 1 in 31**).

## Setup

My entry was an ordinary agent: Gemma 4 31B with a public 40-call configuration (credited in the repository), a prompt and budget rules. I treated every score as a measurement.

The public leaderboard scored 58 tasks and displayed the share solved, truncated to two decimals:

| Displayed score | Tasks solved (of 58) |
|---|---|
| 0.15 | 9 |
| 0.17 | 10 |
| 0.20 | 12 |
| 0.24 | 14 |

Each submission is a single run of the agent, scored on two disjoint halves of the test set. The agent is the same on both halves, so the difference between the two scores is noise.

## Noise model and private check

Before the end I worked with a standard deviation of **σ ≈ 1.56 tasks per run**, taken from a public census of identical resubmissions by another participant. My bench agreed: over three runs on 55 tasks, about ten tasks flipped between solved and unsolved, and ten coin flips have a standard deviation of about 1.6. Under that model, the public and private halves of one run should differ by √2 × 1.56 ≈ **2.2 tasks** (one standard deviation).

The private leaderboard then tested the model on data it had never seen:

| My 12 submissions | Value |
|---|---|
| Mean of (private − public) | +0.08 tasks |
| Standard deviation of (private − public) | 1.93 tasks |
| Implied σ per run | 1.36 tasks (95% CI 0.97–2.32) |
| σ assumed before the end | 1.56 tasks |

The interval contains 1.56: the model predicted the size of the disagreement before I could see it. That is the real result.

The identical finals are a separate matter. With σ between 1.3 and 1.56, one run lands exactly on the diagonal 18–21% of the time, so two in a row has odds of **1 in 22 to 1 in 31**. At my observed rate (4 ties in 12 runs) it is about **1 in 9**. Either way it is chance, and it says nothing about my pipeline.

![Public vs private score of my 12 submissions](https://raw.githubusercontent.com/vghos/gemma4-agent-leaderboard-noise/main/figures/fig_a_my_submissions.png?v=2)

## Best-of-N inflation on the public leaderboard

Kaggle shows each team's best public score. With σ of 1.4 to 1.56 tasks per run, the best of N runs rises on noise alone:

| Runs submitted (N) | Expected gain of the best run |
|---|---|
| 2 | +0.8 tasks |
| 5 | +1.6 to +1.8 tasks |
| 21 | +2.6 to +2.9 tasks |

Twenty-one is the median number of submissions among the 989 teams that showed 0.20 or more in public. The final leaderboards show the effect:

- The share of teams at 0.20 or more in public rises from **0.2%** among single-submission teams to **64%** among teams with 41 or more submissions. In private, no group exceeds **1.1%**.
- Of the **989** teams at 0.20 or more in public, **11** stayed there in private.
- The rank correlation between the two leaderboards is **0.66** over all teams and **0.09** within the public top 2,000.

![Share of teams scoring 0.20 or more, by number of submissions](https://raw.githubusercontent.com/vghos/gemma4-agent-leaderboard-noise/main/figures/fig_b_lottery.png?v=2)

I fitted the simplest model I could defend:

1. each team has a true level;
2. each submission draws a rounded normal around that level;
3. the public leaderboard shows the best draw;
4. the private leaderboard shows the better of two finals, scored on other tasks.

Fitted on public scores only, it predicts the private share at 0.20 or more within **1.6 percentage points** in every group. Choosing σ by the private likelihood gives **1.4 tasks**, a third estimate next to 1.56 and 1.36.

![Mean private score by public score](https://raw.githubusercontent.com/vghos/gemma4-agent-leaderboard-noise/main/figures/fig_c_regression.png?v=2)

## The 0.17 tie block

My score stayed at 10 tasks on both leaderboards. My rank changed because the rest of the field came down.

| Private leaderboard | |
|---|---|
| Teams above 0.17 | 305 |
| Teams at exactly 0.17 | 979 (ranks 306–1,284) |
| Bronze cutoff | rank 723 |
| My position in the 0.17 block | 660th of 979 |

Ties were ordered by submission time. Every 0.17 team that took bronze had submitted its scoring run before my first submission of the competition.

## Choosing the finals

On 30 November, before any private score existed, I wrote down the rule:

1. Pick the configuration by its average level over all its runs.
2. Within it, take the oldest runs, because ties go to the earliest submission.
3. Submit nothing new on the last day.
4. Do not spend a final on the separate small-model prize.

That gave the 40-call configuration at 8 minutes per task, with runs of 10 and 9 tasks. My estimate that day was a **19%** chance of bronze (5–61% depending on assumptions). It did not happen.

Three runs of that family showed 0.15 in public:

| Run | Public | Private |
|---|---|---|
| 8 minutes per task (kept as a final) | 0.15 | 0.15 |
| 6 minutes per task, grep variant | 0.15 | 0.08 |
| 6 minutes per task | 0.15 | 0.13 |

The public scores could not separate them; the rule kept the one that held. Across all their runs, the 8-minute version scored 10 and 9 tasks in private and the plain 6-minute version 8 and 8. These gaps are within about two standard deviations, so they illustrate the rule without proving it.

Two caveats. Picking my two best public scores would also have kept the 10/10 run, and the private leaderboard takes the better final, so my score would have been the same: the rule's value does not show in my own result. The submission date did matter inside the tie block: the 319 teams ranked behind me at 0.17 had all submitted after my 19 November run.

## The agent: time and failures

These measurements come from my local bench, which replayed the grader's setup on public example tasks with a simulated clock.

**Time.** About half of each task's time went to thinking tokens, and tool execution took about a tenth.

![Time per task, by component](https://raw.githubusercontent.com/vghos/gemma4-agent-leaderboard-noise/main/figures/fig_d_time_per_task.png?v=2)

| Change to thinking | Effect |
|---|---|
| Thinking turned off | output tokens −69%; solved tasks 23 → 16 of 55 |
| Thinking capped at 1,024 tokens | time −9%; no measurable change in score |

With thinking off, the agent kept reading until its 39th of 40 tool calls without editing in 15 tasks.

**Failures.** The agent usually found the code, then failed at the change:

- It opened the file that needed fixing in **93–100%** of tasks, edited it in **57–70%**, and made no edit at all in **13–27%**.
- **85%** of the runs that ended without an edit had used up their tool calls while still reading.
- In **32 of 64** failures (two agents on the same 55 tasks), the agent had edited some or all of the right files and still got the behaviour wrong.
- Of 73 failed final patches, **63%** failed on behaviour or message assertions and **27%** on errors a quick check would catch (collection, a missing interface, a wrong call).

![Failure types of two agents on the same 55 bench tasks](https://raw.githubusercontent.com/vghos/gemma4-agent-leaderboard-noise/main/figures/fig_e_failures.png?v=2)

This is why the file localizer I built (top-3 accuracy 74% on development tasks, 90% on the bench set) never got a GPU run: the agent's difficulty was the edit, and the localizer helped with the search.

**Ceiling.** Over three runs on 55 tasks, 18 tasks were solved every time, 27 never, and about 10 sat at the frontier. Any improvement would act on those ten, so I put a realistic ceiling at 11 to 11.5 true tasks on the grader, while the public leaderboard suggested 13 to 14.

## A design dropped on one noisy score

In mid-November I tried a multi-agent design: a root agent, a context-pack skill, a writer and a verifier. On my bench it beat the baseline, solving 11 and 11 of 25 hard tasks against 7 and 10. My rule, written before submitting, said that a public score of 0.10 or less meant the design was broken on the grader. It scored 0.08, then 0.06 for a second version, and I dropped the family.

The private half shows version 1 at 9 tasks, my baseline's level: it was probably working, and simply no better than the baseline. Version 2 really was weak (3 tasks in private). About a week later I wrote in my log that a submission selects nothing; it detects breakdowns and measures a level. A score of 5 from an agent at level 8 or 9 is roughly a two-sigma draw, and I read it as a breakdown. My hard bench set, built from the baseline's failures, may also have flattered the design. A bench should reproduce the orderings you already know before you trust it on new ones.

The experiment log in the repository lists the other failures: disabling thinking, the small model, a steering vector, a LoRA I never trained, and a night of benchmarks that never ran because my PC went to sleep.

## First place

For the first half of November I treated the leader's 0.29 (17 of 58) as a method I was missing, until it disappeared from the leaderboard. It was a scoring flaw, closed on 18 November according to the team that found it. That team won the competition with an entry that, by its authors' own account, made tests pass without fixing the bugs. [Their write-up](https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/by-yurnero-alehandreus-conor) is worth reading on the integrity of SWE benchmarks. Mine covers entries that did fix bugs, and what the leaderboard could and could not tell apart among them.

## Suggestions for the evaluation

With σ of 1.4 to 1.56 tasks per run on 58 tasks, two single runs of the same agent differ by 2.0 to 2.2 tasks (one standard deviation). A 95% interval on the difference between two runs is therefore about **±4 tasks**, or **±0.07** on the displayed score.

| Runs per agent | Smallest true gap detected (5% level, 80% power) |
|---|---|
| 1 | 5.5–6.2 tasks |
| 10 | 1.8–2.0 tasks |
| 31–39 | 1 task |

A single run on roughly 1,800–2,300 tasks would also separate a one-task gap. What I would change:

- show each team's mean (or latest) score instead of its best;
- run a fixed reference agent several times and publish its spread;
- keep scoring two finals on held-out tasks, where the best of two adds less than one task of noise.

## How this was built

I did this work with AI coding agents (Claude) under my direction: I set the goals and the rules each submission had to pass, approved the decisions and chose the finals.

Code, aggregate data, figures and the full experiment log: [github.com/vghos/gemma4-agent-leaderboard-noise](https://github.com/vghos/gemma4-agent-leaderboard-noise).
