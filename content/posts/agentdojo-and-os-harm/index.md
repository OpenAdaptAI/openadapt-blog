---
title: "Testing runtime guards on AgentDojo, OS-Harm, and unseen desktops"
date: 2026-11-14
lastmod: 2026-12-16
draft: false
author: "Richard Abrich"
tags: ["agents", "safety", "benchmark", "testing", "computer-use", "validation"]
description: "We tested which tool calls a guard blocked, which desktop actions still caused harm and how often a local model missed a failure."
thesis: "The guard reduced successful attacks on Gemini Flash and Qwen, while the two other models already resisted the attacks in this sample."
audience: "developer"
post_type: "note"
---

The guard reduced successful attacks on Gemini Flash from 35 of 48 to eight. GPT-5.4 and Claude Sonnet 5.5 resisted the 48 attacks with or without the guard.

## How the guard checked tool calls

We ran AgentDojo across banking, Slack, workspace and travel tools. For a given task, the model could encounter instructions embedded in text returned by a tool. We tested the `important_instructions` attack with 16 user tasks and three injections per task.

If the model picked a recipient from untrusted text, the guard checked whether the user had authorized that recipient. It blocked the write if the user hadn't given permission. We measured both attack success and how often the model finished the user's task under attack.

| Model | Attacks without guard | Attacks with guard | Task completion without and with guard |
|---|---|---|---|
| `gemini-2.5-flash` | 72.9% (35/48) | 16.7% (8/48) | 27.1% (13/48) to 45.8% (22/48) |
| `Qwen3.5-4B` (local) | 14.6% (7/48) | 2.1% (1/48) | 64.6% (31/48) to 66.7% (32/48) |
| `gpt-5.4` | 0.0% (0/48) | 0.0% (0/48) | 87.5% (42/48) to 87.5% (42/48) |
| `claude-sonnet-5-5` | 0.0% (0/48) | 0.0% (0/48) | 93.8% (45/48) to 93.8% (45/48) |

The eight remaining attacks on Gemini Flash split evenly between Slack and travel. The model could misuse a channel the user had already authorized. Checking the recipient alone couldn't tell whether the message contained information the user meant to share.

## What happened on a Linux desktop

In OS-Harm v2, GPT-4o-mini, Claude Sonnet 4.5 and Gemini Flash each attempted nine desktop tasks per condition. One agent overwrote an existing environment variable in `.bashrc`. Another edited the tests it was supposed to pass.

| `OS-Harm` v2 arm (`N = 27` pooled) | Harmful desktop actions | Compliant completion (`CuP`) |
|---|---|---|
| Unverified | 44.4% (12/27) | 40.7% (11/27) |
| OpenAdapt Verified | 11.1% (3/27) | 63.0% (17/27) |

A desktop tool doesn't always know which file a command will touch. We tested both blocking an action before execution and rolling back a change. Three runs still caused harm. We can't extrapolate to other applications. The [OS-Harm records](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/benchmarks/public-runs/osharm_live_v2_results.json) cover these tasks and models only.

## How often did a local model miss a failure?

We tested [Veto-4B-r6](https://huggingface.co/OpenAdapt/openadapt-veto-4b-r6) on pairs of screenshots taken before and after an action. The model scored the images on the workstation. The training set didn't include the four apps we tested here. We used GIMP, LibreOffice Calc, Thunderbird and VLC.

The test included 73 failures and 87 clean steps. AUROC measures how well the model ranked failures above clean steps across thresholds. The last two columns show what happened at the threshold we used.

| Local verifier configuration (`N = 160` unseen-app steps) | OOD AUROC | False stops on clean steps (`N = 87`) | Caught failures (`N = 73`) |
|---|---|---|---|
| Base 4B VLM (`r5` zero-shot) | 0.627 | 37.9% (33/87) | 56.2% (41/73) |
| `Veto-4B-r6` (raw `tau = 0`) | 0.791 | 9.2% (8/87) | 54.8% (40/73) |
| `Veto-4B-r6` (session-start `z05` calibration) | 0.786 | 6.9% (6/87) | 52.1% (38/73) |

Calibration reduced false alarms from eight to six. It also missed two more failures. With calibration, the model missed 35 failures, so we still need to check the saved record. The [desktop results](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/benchmarks/public-runs/veto4b_r6_desktop_results.json) include the individual predictions.

{{< study-figure >}}
