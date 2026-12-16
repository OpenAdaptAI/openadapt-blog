---
title: "OpenEMR referrals took 22.5 seconds by browser and 3.3 seconds by API"
date: 2026-11-20
lastmod: 2026-12-16
draft: false
author: "Richard Abrich"
tags: ["openadapt-flow", "api", "gui-automation", "openemr", "benchmark", "validation"]
description: "We timed two ways to submit a synthetic referral on one local server. The clock included sign-in and a REST check of the saved record."
thesis: "The API reduced median referral time in a local comparison of two paths through the same compiled workflow."
audience: "developer"
post_type: "note"
---

We ran the same referral workflow on a local OpenEMR test server. Median time fell from 22.5 seconds across nine timed browser runs to 3.3 seconds across 16 timed API runs. Both paths saved the 18 normal referrals correctly.

The timer started with a fresh browser session and included sign-in, submission and a REST check of the saved record. We disabled approval and durable recovery for this test. You won't see the duration of an individual HTTP request in these medians.

**Correction, December 16, 2026.** Our earlier comparison mixed these results with a separate agent study that checked database fields using SQL. We've withdrawn that speed comparison. The browser path here used 29 browser actions, including typing.

## What changed between runs

On October 19, 2026, we alternated blocks of runs using the same compiled bundle on one test server. With the API step off, OpenAdapt filled in the form through the browser. With it on, the workflow sent one request to save the referral. We enabled that step for this test. You can't assume that a recorded workflow supports it.

{{< study-figure "table" >}}

The benchmark counted correct saves even when the machine was too busy for a reliable timing. For the medians it kept correct runs where the host's one-minute load was at most 12 at both the start and the end. That left nine browser runs and 16 API runs. The timing samples differ, so you can't use them to estimate the time saved on a particular referral.

## Who checked the record?

The runtime reported `COMPLETED_UNVERIFIED`. The benchmark then queried OpenEMR through its REST interface and compared the result with the expected record. In the [browser log](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/packages/flow/benchmark/scoreboard/raw/openemr_referral/program/api-tier-2026-10-19/items.csv) and [API log](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/packages/flow/benchmark/scoreboard/raw/openemr_referral/program_api/api-tier-2026-10-19/items.csv), compare `transaction_outcome` in the detail column with the separate `readback` column.

We also tried a possible duplicate. The workflow expected OpenEMR to report that it had found no matches. When that check failed, both paths stopped before saving. We didn't include duplicate cases in the normal referral timings.

For the full [October 19 results](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/packages/flow/benchmark/scoreboard/SCOREBOARD.md#L75-L84), look for `api-tier-2026-10-19`. If your workflow requires staff approval or recovery after an interruption, time those steps separately before estimating how long your queue will take.
