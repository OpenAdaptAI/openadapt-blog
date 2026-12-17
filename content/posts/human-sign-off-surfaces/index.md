---
title: "When an agent stops, should you approve it or check the record?"
date: 2026-11-16
lastmod: 2026-12-16
draft: false
author: "Richard Abrich"
tags: ["automation", "agents", "safety", "validation", "openemr", "openadapt-flow"]
description: "How to review a proposed change, check an uncertain save and avoid a duplicate submission."
thesis: "Approval gives an agent permission to submit a change. The target application shows whether it succeeded."
audience: "practitioner"
post_type: "note"
---

If the agent stopped before submitting, inspect the form. If it stopped after submitting, check the record before trying again.

In a synthetic referral test, OpenEMR found an existing patient with the same name as the incoming referral. The birth dates differed by five days. The workflow stopped at the duplicate warning. A reviewer could compare the two identities before deciding whether to create a chart.

If you don't see a reply after submission, don't assume the save failed. The server may have saved the record before the connection dropped. That's when a retry can create a duplicate.

{{< study-figure "table" >}}

## Where to review the change

In Chrome, use the extension's staging mode to review the filled form in the active tab. On a desktop, inspect the pending action locally. If you pair a phone for review, check which details the device receives and who can access it.

For a shared queue, an administrator grants reviewer access and configures the workflow to send masked proposals to [Prepare](https://docs.openadapt.ai/cloud/prepare-queue/). Connecting a runner alone doesn't populate the queue. Review the field choices and resolve conflicts before approving. You can [try a sample decision](https://app.openadapt.ai/prepare?demo=1) without submitting a claim.

For a browser agent, the [Flow 4.2.0 wrapper example](/posts/openadapt-kernel/#wrap-an-existing-browser-agent) shows how to attend a test run. The default MCP server simulates a workflow. Follow the [production setup](https://docs.openadapt.ai/how-to/connect-an-agent/#serve-your-own-workflows) to make specific workflows available.

## What leaves the workstation

Configure and test [local masking](https://docs.openadapt.ai/security/data-handling/) on synthetic data before working with private records. Inspect what the model receives, including images. Recordings and run reports can contain identifiers. Don't share the original files. Restrict access to them and check the model and verifier destinations.

Cloud Self-Serve supports non-regulated test data only. For regulated work, arrange a reviewed local or VPC deployment. A connector alone doesn't establish those controls.

Cloud Self-Serve includes 100 free hosted runs per month, then $0.05 per run. [Compare plans](https://openadapt.ai/pricing).

A hosted run counts toward your allowance when it reaches a recorded result, including a stop for review. Failed runs and requests refused before execution do not count.

## What a decision receipt proves

Signing requires a configured key. Without one, Prepare records an unsigned digest. A matching digest lets you check the decision against that value. A verified signature also ties it to a key you can check against the one you trust. Neither tells you whether the portal saved the change.

## How often did a correct save go to review?

In [two HealthAdminBench experiments](/posts/healthadminbench-multi-tab-verification/#results), two models ran 12 tasks apiece. The active-tab check sent 5/24 runs to review unnecessarily. The separate second-tab experiment sent 1/24. With the second tab, 12/24 runs finished successfully, 11/24 without review. Silent errors persisted in 10/24 runs.
