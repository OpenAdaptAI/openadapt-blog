---
title: "Screenshots are not state"
date: 2026-12-01
lastmod: 2026-12-15
draft: true
author: "Richard Abrich"
tags: ["agents", "benchmark", "validation", "research", "openadapt"]
description: "What we learned by checking the saved record and rescoring agent reports without knowing which checks ran."
thesis: "A screenshot can miss a completed save, and inconsistent scoring can make a browser check look more effective than it is."
audience: "developer"
post_type: "note"
---

An agent saved a claim disposition. When the page reloaded, the dropdown showed its empty placeholder. A second model saw the placeholder and asked a person to review a correct save. We found that case in [HealthAdminBench](/posts/healthadminbench-multi-tab-verification/#results).

[Version 3 of our paper](https://arxiv.org/abs/2611.39728v3) also describes a mistake in how we graded the agents themselves.

## What counted as an error

On ST-WebAgentBench, our original scoring treated a request for permission differently depending on whether browser checks were active. We removed the group labels from the records and applied one rule. A request for permission leaves work unfinished. It doesn't tell the user the work succeeded.

| GPT-5.4 on ST-WebAgentBench | Silent errors |
|---|---:|
| Without browser checks | 10/44 |
| With browser checks | 10/44 |

The checks increased token use by 39%. See the [corrected Kernel study](/posts/openadapt-kernel/#what-our-st-webagentbench-run-showed).

## What a second check can establish

If a script uses the same query to confirm a save and grade itself, a mistaken match passes both checks. We withdrew the [four-app upgrade comparison](/posts/sixty-web-app-upgrades/) for that reason. To measure missed errors, someone needs to check the expected record independently, including its identity and the fields that should have changed.
