# Agent configurations

Every submission I made ran Gemma 4 31B through one of two public configurations, either unchanged or with one small change. Both are copied here byte for byte from public Kaggle notebooks released under the Apache 2.0 licence. The licence notice was checked on each notebook page on 3 December 2026.

## `public_40call_8min/`: my two finals (submissions 7 and 8)

- Source: the notebook "LB 0.22 | 3 tweaks, 40 tool calls, no training" by bliverrigpdoge, https://www.kaggle.com/code/bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training (Apache 2.0).
- That notebook builds on "Gemma 4 Agent Budget-Fit Single Agent" (version 5) by verracodeguacas, https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent (Apache 2.0).
- Not modified. Settings: 40 tool calls, 8 minutes per task, thinking budget 4,096 tokens, temperature 0.2. The prompt asks for an edit by the 12th call and a quick exit after `submit_patch`.

## `budget_aware_v2/`: my baseline (submission 1)

- Source: the notebook "Gemma 4 | Budget - Aware Coding Agent v2" by flexonafft, https://www.kaggle.com/code/flexonafft/gemma-4-budget-aware-coding-agent-v2 (Apache 2.0). Its prompt adapts the "SuperAgent" notebook by Matterhorn3838 (Apache 2.0).
- Not modified. Settings: 28 tool calls, 8 minutes per task, thinking budget 4,096 tokens, temperature 0.2.

## The other submissions, as changes to these two

| # | Base | Change | Public / private |
|---|---|---|---|
| 2 | `budget_aware_v2` | `max_time_minutes: 6` in `eval_config.yaml` (the prompt still says 8 minutes) | 0.15 / 0.13 |
| 3 | `budget_aware_v2` | as 2, plus `thinking_budget: 1024` in `configs/sampling.yaml` | 0.13 / 0.13 |
| 6 | `budget_aware_v2` | as 2, plus `adapter: <name>` under `model:` in `agent.yaml`, pointing to an identity LoRA adapter (rank 8 on `q_proj` and `v_proj`, B = 0, so it changes no output). A probe of the adapter serving path; the adapter weights are not included | 0.13 / 0.15 |
| 9 | `public_40call_8min` | 6 minutes (in `eval_config.yaml` and in the two places the prompt says "8 minutes"), plus one prompt line, quoted below | 0.15 / 0.08 |
| 10, 12 | `public_40call_8min` | 6 minutes, as above | 0.15 / 0.13 and 0.13 / 0.13 |
| 11 | `public_40call_8min` | 6 minutes, plus `temperature: 1.0` and `top_k: 64` in `configs/sampling.yaml` | 0.12 / 0.15 |

The line added in submission 9, after the line about searching for the most specific identifier:

```
- If the issue names no file, function or class (it only describes a symptom), do ONE combined search: pick 3 to 5 distinctive words from the issue (message text, option or flag names, the behaviour) and run `git grep -c -i -E 'word1|word2|word3' -- '*.py' | sort -t: -k2 -nr | head -10`, then read the top files first.
```

## Not included

Submissions 4 and 5 used a multi-agent design (a root agent, a context-pack skill, a writer and a verifier sub-agent). Its skill carries a file-ranking prior that I fitted on the competition's public task data, so I leave the whole design out. It is described in the main README and in `EXPERIMENT_LOG.md`.
