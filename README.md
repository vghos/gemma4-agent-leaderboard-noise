# Measuring a coding agent on a noisy leaderboard

This repository is my write-up of the Kaggle competition *Google - The Gemma 4 Developer Agent Competition* (November to December 2026). My entry finished 965th of 7,238 teams on the private leaderboard with a score of 0.17, after sitting 3,390th on the public board with the same score.

My final entry was an ordinary agent built on a public configuration. What I think is worth sharing is how I measured: a paired bench that simulated the grader's clock, decision rules written before each result, and a noise model of the leaderboard that I could test once the private scores came out. The model passed that test. Most of my ideas did not pass theirs, and this repository logs them too.

The short version for Kaggle readers is [WRITEUP_KAGGLE.md](WRITEUP_KAGGLE.md). Every experiment, with its rule and outcome, is in [EXPERIMENT_LOG.md](EXPERIMENT_LOG.md).

## The problem

Each entry was a declarative agent: a YAML configuration, a system prompt, optional skills and, optionally, a LoRA adapter of rank 128 or less. The grader served Gemma 4 31B (4-bit weights, QAT W4A16) with vLLM on four L4 GPUs, with a 32,768-token context. It ran the agent on about 120 real issues from open-source repositories, one after another, inside a 12-hour limit. Going over the limit failed the whole submission. Hidden tests decided whether each patch fixed its issue.

The public board scored 58 of those tasks and displayed the share solved, truncated to two decimals. That makes the scale coarse: 0.15 is 9 tasks, 0.17 is 10, 0.20 is 12, and one task is worth 0.017. The private board scored the other half.

## Result

| | Public | Private |
|---|---|---|
| My best submission | 0.17 (10 tasks), rank 3,390 | 0.17 (10 tasks), rank 965 |
| First place | 0.25 (15 tasks), rank 1 | 0.34 (20 tasks), rank 1 |

Bronze ended at rank 723. That rank sits inside a block of 979 teams tied at 0.17 (ranks 306 to 1,284), ordered by submission time. I was 660th in the block. Every 0.17 team that took bronze had submitted its scoring run before my first submission of the competition.

I did not climb 2,425 places. My score stayed where it was and the field came down to it, because the public board had shown each team the best of many noisy draws.

## Method

### A paired bench with a simulated grader clock

The grader's machine was available on Kaggle as four L4 GPUs with a weekly quota of 30 GPU-hours. I used it as a bench. Each pass ran an agent on a fixed set of tasks from the public examples provided with the competition (30 tasks, later 55), with 10 concurrent streams to fit in the quota. The grader runs one task at a time, so I did not trust wall time. Instead, each pass logged every model call and tool call, and a clock model replayed it at measured single-stream rates: prefill and decoding for each call, the measured duration of each tool, and the context-compaction calls the agent framework makes behind the trace. Each task's own tests then judged the final working tree at the grader's time cap, under an optimistic and a pessimistic clock.

Two fidelity errors are worth admitting. The trace hid the context-compaction calls (1.4 per task, 8% more output tokens); I found them by reconciling the server's token counter with the trace. And for a week the bench ran without the official environment variables, with a KV cache of 45,712 tokens instead of 36,432.

Two passes of the same agent on the same 30 tasks solved 12 and 15; five tasks changed outcome. From then on I made no "better" claim on fewer than 60 pooled tasks, or on a gap under 3 tasks per pass.

### Rules written before the result

Every experiment in the log has a hypothesis, a predicted value and a decision rule, written before the run. When I deviated from a rule, I wrote it down (once, for a wall-time criterion missed by 3%). A proposed amendment after the fact was refused. Analyses computed after the data are marked as such.

This slowed me down. It also kept me from adopting a candidate that gained 2 tasks on its first pass and lost 5 on its second.

### A noise model for the leaderboard

Each team has a true level (in tasks out of 58). Each submission draws a rounded normal around that level with a per-pass standard deviation σ. The public board shows the best draw; the private board shows the better of the two chosen finals, scored on the other half of the tasks. I fit the distribution of true levels per submission-count group on public scores only (a nonparametric maximum likelihood fit), then predict each team's private score.

I have four estimates of σ, from four different sources:

- 1.56 tasks, from a public census of identical resubmissions by another participant, which I used before the end;
- about 1.6, from my own bench: about ten "frontier" tasks per pass that an agent solves half the time;
- 1.4, chosen by the likelihood of the private scores across the whole leaderboard (1.3 and 1.5 fit clearly worse);
- 1.36 (95% interval 0.97 to 2.32), from the gap between the two halves of my own 12 runs.

## What I found

### 1. The public board measured submission count as much as skill

The share of teams showing 0.20 or more in public rises from 0.2% among single-submission teams to 64% among teams with 41 or more submissions. On the private board it stays at or below 1.1% in every group. Of the 989 teams at 0.20+ in public, 11 stayed there. The rank correlation between the two boards is 0.66 overall and 0.09 within the public top 2,000; only 130 of the public top 723 stayed in the private top 723.

![Share of teams at 0.20 or more, by number of submissions](figures/fig_b_lottery.png)

The best-of-N model, fitted on public scores alone, predicts the private share at 0.20+ within 1.6 percentage points in every group. Above 9 public tasks, five more public tasks bought less than one private task on average.

![Mean private score by public score](figures/fig_c_regression.png)

### 2. The private reveal was an out-of-sample test of the noise model, and the model passed

Each submission is one run scored on two halves, so the gap between its public and private scores is noise with the agent held fixed. The model said that gap should have a standard deviation of about 2.2 tasks. Over my 12 submissions it was 1.93, with a mean of +0.08.

Both of my finals scored the same on both halves (10 and 10, 9 and 9). Under the model that happens with a chance of about 1 in 22 to 1 in 31; at my observed rate of ties, about 1 in 9. It is luck, and I do not read anything into it.

![My 12 submissions, public half against private half](figures/fig_a_my_submissions.png)

### 3. The agents found the code; they failed at the change

On the bench, the baseline agent opened the file that needed fixing in 93 to 100% of tasks. It edited that file in only 57 to 70%, and made no edit at all in 13 to 27%. Of the runs that ended with no edit, 85% ran out of tool calls while still reading. When I classified 64 failures of two agents on the same 55 tasks, half had edited some or all of the right files and still got the behaviour wrong. A separate count of 73 failed final patches found 63% failing on behaviour or message assertions, and 27% on errors a quick check would catch (collection, a missing interface, a wrong call).

![Failure types of two agents on the same 55 tasks](figures/fig_e_failures.png)

This is why the file localizer I built (top-3 accuracy 74% on dev tasks, 90% on the bench set) never got a GPU pass: it solved a problem the agent did not have.

### 4. Thinking was where the time went, and it was not wasted

About half of the agent's time per task went to thinking tokens; tools themselves took a tenth.

![Where an agent's time on one task goes](figures/fig_d_time_per_task.png)

Turning thinking off cut output tokens by 69%. It also dropped the solved count from 23 to 16 of 55: in 15 tasks the agent read until its 39th of 40 tool calls without editing. Capping thinking at 1,024 tokens saved 9% of time with no measurable change in score.

### 5. The ceiling was about ten tasks wide

Over three runs on 55 tasks, 18 were solved every time, 27 never, and only about 10 sat at the frontier. Ten coin-flip tasks give a per-pass σ of about 1.6, matching the leaderboard noise. Any mechanism would act on those ten tasks, so I put a realistic ceiling at 11 to 11.5 true tasks on the grader, not the 13 to 14 the public board suggested.

## What did not work, and why

**A multi-agent design.** A root agent, a context-pack skill, a writer and a verifier. On a hard bench set it solved 11 and 12 of 25 tasks against my baseline's 7 and 10. On the grader it scored 0.08, then a second version 0.06, and my pre-written rule (0.10 or less means broken) dropped the family. The private half later showed version 1 at 9 tasks, the level of my baseline: probably not broken, just not better. Version 2 really was weak. A week after that decision I wrote down that a single submission selects nothing, and that applied to my own decision. My hard bench set had been built from the baseline's unstable and never-solved tasks, which may have flattered a design aimed at them. A bench should reproduce orderings you already know before you use it to rank new designs.

**Tools that answered the wrong question.** A context pack (F1 61% against a 70% threshold), a filter for self-written reproduction tests (27% good against 50%), and selectors among candidate patches (none beat a random non-empty patch by a full task). Each missed its threshold or, like the localizer, passed without mattering.

**A LoRA I never trained.** I measured the serving cost first: with an adapter, the KV cache fell from 36,720 to 27,936 tokens and single-stream throughput to 0.87 of the base. An identity adapter then ran on the grader and scored normally (0.13 public, 0.15 private), so the path worked. Training did not follow. The baseline was nearly deterministic at temperature 0.2 (two draws on 40 tasks disagreed on 4), so distilling its own successes would teach it little. The training pilot reached 11 to 12 TFLOPS against the 25 to 45 I had predicted, about 9.7 hours of weekly quota per epoch. Another open model I probed as a teacher solved 0 of 17.

**A steering vector.** A rank-1 direction between "about to read" and "about to edit" states separated them well (probe AUC up to 0.89), but it was not stable across halves of the tasks (cosine 0.867 against the 0.9 I required). My rule stopped it there.

**The small model.** Gemma 4 E4B solved 6 of 55 bench tasks without thinking, far from a level that would justify a final.

**The night that never ran.** On 28 November an automatic bench was due to test higher sampling temperatures, which my model said could raise the podium chance more than they cost in level. My PC went to sleep, the Kaggle token had expired the day before, and nothing ran.

**The 0.29.** For the first half of November I treated the leader's public 0.29 (17 of 58) as a method I was missing. It was a scoring flaw, closed on 18 November according to the team that found it.

## How I picked the finals

On 30 November, before any private score existed, I wrote the rule: pick the configuration by its level over all its passes, take its oldest passes (ties go to the earliest submission), submit nothing on the last day, no small-model final. That gave the public 40-call configuration at 8 minutes, with public draws of 10 and 9 tasks, and an estimated 19% chance of bronze (5 to 61%).

Picking my two best public scores would have kept the same 10/10 run, so my final score would have been the same; the rule's value does not show in my result. The oldest pass did matter inside the tie block: the 319 teams behind me at 0.17 had all submitted after my 19 November run.

## The first place

The competition was won by an entry that, by its authors' own account, made tests pass without fixing the bugs. [Their writeup](https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/by-yurnero-alehandreus-conor) is worth reading on the integrity of SWE benchmarks. This repository is about entries that did fix bugs, and what the board could and could not tell apart among them.

## What I would change in the evaluation

With σ between 1.4 and 1.56 tasks per pass on 58 tasks (`analysis/eval_power.py`), one pass each detects a true gap of 5.5 to 6.2 tasks at the 5% level with 80% power, and ten passes each 1.8 to 2.0. Separating a one-task gap takes 31 to 39 passes each, or one pass on roughly 1,800 to 2,300 tasks. The best of 21 passes, the median among public 0.20+ teams, adds 2.6 to 2.9 tasks of noise; the best of two adds less than one.

So I would show each team's mean (or latest) score rather than its best, run a fixed reference agent several times and publish its spread, and keep scoring two finals on held-out tasks.

## Limits

- The noise model gives every configuration the same σ and uses a normal approximation. In the middle submission groups it underpredicts the private mean by up to half a task.
- My own evidence is thin: 12 submissions, and an implied σ whose 95% interval runs from 0.97 to 2.32.
- The bench used public example tasks from a handful of repositories; the hidden set used other repositories. That gap is my best explanation for the bench ranking the multi-agent design above my baseline when the grader did not.
- The bench clock is a model, reported as an optimistic and a pessimistic bound.
- The leaderboard data is one snapshot taken after the end, with team names and identifiers removed.

## Repository layout

```
WRITEUP_KAGGLE.md      the short version posted on Kaggle
EXPERIMENT_LOG.md      every idea: hypothesis, rule written before, result, decision
figures/               five figures, PNG and SVG
analysis/              one script per figure, plus the noise model and the evaluation arithmetic
data/                  aggregate inputs (see data/SOURCES.md for where each number comes from)
data/derived/          outputs of the analysis scripts
configs/               the agent configurations I submitted, with their public sources
LICENSE
```

To rebuild everything (Python 3.12 with numpy, scipy and matplotlib; I used numpy 2.4, scipy 1.17 and matplotlib 3.9):

```
python analysis/lottery.py           # fits the noise model over a grid of sigma; takes a few minutes
python analysis/eval_power.py
python analysis/finals_check.py
python analysis/leaderboard_stats.py
python analysis/fig_a_my_submissions.py   # and fig_b to fig_e
```

What is not here: the bench code, because it hard-codes task identifiers and copies parts of the competition harness; any competition data (task statements, repositories, patches, test names or per-task traces); and the multi-agent design, whose skill carries a prior fitted on competition task data. The leaderboard file has ranks, scores and submission counts only.

## How this was built

I did this work with AI coding agents (Claude) under my direction: I set the goals and the rules each submission had to pass, approved the decisions and chose the finals.

## License

Apache License 2.0 (see `LICENSE`). The files under `configs/` are copies or small modifications of public Kaggle notebooks released under the same licence; their authors are credited in `configs/README.md`.
