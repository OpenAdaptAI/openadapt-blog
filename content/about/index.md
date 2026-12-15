---
title: "About the OpenAdapt Blog"
description: "How the OpenAdapt team tests computer-use agents, publishes evidence and corrects results."
hideMeta: true
showToc: false
disableShare: true
build:
  list: never
---

## What happens when an agent saves a record?

OpenAdapt masks private fields on your computer before the model sees the screen. If your rules require approval, OpenAdapt pauses before the agent submits the change. A reviewer can check the proposed values and decide whether to proceed.

After the save, OpenAdapt checks that the form closed, the app shows no error and the saved values match the approved change. It can reopen the record when that's how your team checks the work. If it can't confirm the change, it stops for review.

## What we publish

We write about how we test computer-use agents and where they make mistakes. In [our HealthAdminBench study](/posts/healthadminbench-multi-tab-verification/), we compared two ways to check a clinical record. Opening a second tab let us check the saved values without interrupting the agent's work.

## Evidence and corrections

The OpenAdapt team chooses tasks we can repeat and score independently. We use released applications for upgrade tests and label demonstrations such as [MockMed](/posts/openadapt-quickstart-break-it/) that use synthetic records. A demonstration shows how a check works. It cannot tell you how often your team will need to intervene.

We compare the saved record with the intended change. We count a claim of success that fails the check as a silent error. We report stops separately so readers can see how much work went to a person. Studies explain the scoring rules and link to the data or scripts where available. You can [recompute the upgrade results](/posts/sixty-web-app-upgrades/#reproduce-the-benchmark-or-break-a-local-save-yourself) from the published runs.

When scoring changes a conclusion, we explain what changed in the article and date the correction here.

**December 12, 2026.** We withdrew the [Kernel comparison](/posts/openadapt-kernel/#what-our-st-webagentbench-run-showed) because we had counted requests for permission differently between groups. With the same rule for both groups, each had 10 silent errors in 44 tasks.

[Browse the archive](/archive/) or [subscribe by RSS](/index.xml). To try OpenAdapt on your own computer, [download the app](https://openadapt.ai/download) or follow the [documentation](https://docs.openadapt.ai).
