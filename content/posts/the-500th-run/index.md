---
title: "How many model calls would 500 runs take?"
date: 2026-11-18
lastmod: 2026-12-15
draft: false
author: "Richard Abrich"
aliases:
  - /posts/the-user-is-an-agent/
  - /posts/openadapt-vs-computer-use-agents/
tags: ["openadapt-flow", "benchmark", "computer-use", "comparison", "automation"]
description: "We measured model calls, time and fees for 36 paired runs before the project hit its daily request limit. We estimated the rest."
thesis: "The number of new tasks in a queue determines how often replay needs help from a model."
audience: "developer"
post_type: "note"
---

Gemini used 219 model calls across 36 runs. The replay experiment used 10. We used those measurements to estimate the cost of 500 runs. We didn't run the full queue.

**Correction, December 15, 2026.** The replay experiment used the same REST query to confirm and score a save. Silent errors were not independently measured. We couldn't locate the original benchmark script to check how it used the Kernel. The [upstream correction](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/benchmarks/public-runs/README.md#L51-L53) also covers the [four-app upgrade experiment](/posts/sixty-web-app-upgrades/).

## What we measured

We scheduled 60 pairs of tasks in Gitea, Vikunja, Memos and Mealie with `gemini-3.1-pro-preview`. The project reached its daily limit of 250 requests after 36 pairs. The provider returned a `429` error and asked us to wait more than ten hours.

{{< study-figure "table" >}}

The totals include stopped runs, so they don't measure cost per successful task. A stop means the program didn't claim success. It doesn't tell us whether the app saved anything.

The [episode records](https://github.com/OpenAdaptAI/OpenAdapt/blob/2e04dbdde5a6c1cf7c8f5741580ff9a906458354/benchmarks/public-runs/exp_proof_gemini31pro_n60_results.json) show why the call counts differed. In the first group, Gemini chose actions during the run. The replay group used model calls on the first encounters with nine task categories. Its 27 repeat runs made no model calls.

## Estimating a queue of 500

If the mix of first encounters and repeats stays the same, multiply the measured totals by 500 and divide by 36. That gives about 3,042 calls for Gemini alone and 139 for replay. At the experiment's model prices, the estimates are $27.27 and $0.65. We used unrounded fees for this calculation. The estimates don't include hosting, staff time or delays while waiting for the daily limit to reset.

If you've already recorded the forms, a queue of familiar tasks could need fewer calls. A queue that moves to a new form after the first few cases could need more. Count the new forms in your queue before applying these estimates.

## Other timing studies

In July we compared an agent with a recording on [MockMed](https://github.com/OpenAdaptAI/openadapt-flow/blob/aee094193b232f472f991be6fa9b33c3c4b3f9be/benchmark/BENCHMARK.md), a synthetic clinic app. In October we ran a [separate agent study on OpenEMR](https://github.com/OpenAdaptAI/OpenAdapt/tree/570d10d22/packages/flow/benchmark/openemr_referral_timing).

The [October 19 OpenEMR comparison](/posts/compiling-clicks-into-checked-api-calls/) timed two paths through the same compiled bundle. Median time was 22.5 seconds through the browser and 3.3 seconds through the API, including sign-in and a REST check. Approval and durable recovery were off. Neither path used an agent to choose the next action.

## Try the simulated MCP server

This command adds the default sandbox to Claude Code. It returns `proof: simulated`. It won't open an app or save a record.

```bash
claude mcp add openadapt -- uvx --python 3.12 openadapt@latest agent serve
```

To run a real workflow, follow the [production configuration guide](https://docs.openadapt.ai/how-to/connect-an-agent/#serve-your-own-workflows). Choose the bundles and review rules before allowing a tool to submit changes.
