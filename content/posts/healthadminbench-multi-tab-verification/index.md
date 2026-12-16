---
title: "Checking clinical saves in a second tab on HealthAdminBench"
date: 2026-11-25
lastmod: 2026-12-16
draft: false
author: "Richard Abrich"
tags: ["openadapt-flow", "openemr", "benchmark", "computer-use", "safety", "validation"]
description: "A saved disposition looked blank after a reload. It accounted for the only unnecessary review in the second-tab experiment."
thesis: "Checking a separate tab sent fewer correct saves to review in our tests, but ten errors still went unnoticed."
audience: "practitioner"
post_type: "note"
---

Checking the active tab sent five correct runs out of 24 to human review. Checking a second tab sent one. With the second tab, 12 runs finished successfully, 11 without human review. Ten errors still went unnoticed.

## The saved disposition that looked blank

Claude finished a claim denial task called `denial-easy-2`. The benchmark credited the full task. When a second model checked the reloaded page, the text it saw for **Triage Disposition** began with the placeholder `-- Select Dis`. It reported that the disposition and note were missing and asked someone to review the case.

The same warning on two GPT-5.4 runs identified real omissions. To tell the difference, we compared the review decisions with the benchmark's score for the saved work.

## Results {#results}

We ran 12 [HealthAdminBench tasks](https://github.com/som-shahlab/health-admin-bench) with two models, GPT-5.4 and Claude Sonnet 5.5. That gave us 24 runs per condition. We didn't reuse the baseline between experiments. A baseline run used the agent alone.

{{< study-figure "table" >}}

| Silent errors | Agent alone | With checks |
|---|---:|---:|
| Active-tab experiment | 17/24 | 11/24 |
| Second-tab experiment | 14/24 | 10/24 |

In the second experiment, full completion rose from 10/24 without checks to 12/24 with checks. The unnecessary review accounts for the difference between full completion and autonomous completion. A silent error means the agent reported success when the task was incomplete. We counted unnecessary reviews across the full set of runs in that condition. We didn't limit the denominator to successful runs.

**Correction, December 16, 2026.** We previously combined the two baselines and described the denominator as clean runs. The baseline error counts differed before we added the checks, so these experiments can't isolate the effect of changing tabs.

## How to check a save across portals

An agent can file an appeal in a payer portal, then return to the worklist in the medical record system. Refreshing the worklist won't show the saved appeal. A read-only tab can reopen the appeal while the agent keeps its place. Check that the portal shows the right case and the saved fields. If a field still looks blank, confirm its value in the record before asking the agent to submit again.

Compare the [active-tab records](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/benchmarks/public-runs/clean_hab_results.json) and [second-tab records](https://github.com/OpenAdaptAI/OpenAdapt/blob/2e04dbdde5a6c1cf7c8f5741580ff9a906458354/benchmarks/public-runs/clean_hab_multitab_results.json). In `pooled_n24`, subtract `true_escalation_count` from `escalation_count` to count unnecessary reviews. The [revised paper](https://arxiv.org/pdf/2611.39728v3#page=12) reports the experiments separately.
