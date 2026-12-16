---
title: "About the OpenAdapt Blog"
description: "How the OpenAdapt team tests computer-use agents, publishes evidence and corrects results."
lastmod: 2026-12-16
hideMeta: true
showToc: false
disableShare: true
build:
  list: never
---

## What happens when an agent saves a record?

We test computer-use agents on real applications. We check that the form closed, the app showed no error and the expected values appeared on the right record. When staff would reopen the record, we test that too. In [HealthAdminBench](/posts/healthadminbench-multi-tab-verification/), a fresh view of one saved field still showed an empty placeholder.

Before working with private records, configure and test [local masking](https://docs.openadapt.ai/security/data-handling/) with synthetic data. Check the files and images that a model or reviewer can see. Cloud Self-Serve supports non-regulated test data only. For regulated work, arrange a reviewed local or VPC deployment.

Configure the workflow to send masked proposals to [Prepare](https://docs.openadapt.ai/cloud/prepare-queue/). Signing a decision requires a configured key. Approval grants permission to submit. Reopen the record in the target app to confirm the save before retrying.

## Evidence and corrections

We compare the saved record with the intended change. We call a false report of success a silent error. We count stops separately. Our [local demonstration](/posts/openadapt-quickstart-break-it/) uses synthetic clinic records to show how a check works. It can't predict how often your staff will need to intervene.

**December 16, 2026.** We separated the [HealthAdminBench baselines](/posts/healthadminbench-multi-tab-verification/#results) and distinguished full completion from completion without review. We also corrected the [OpenEMR timing comparison](/posts/compiling-clicks-into-checked-api-calls/) to cover two paths through the same workflow. A separate study timed the agent.

**December 15, 2026.** We withdrew the [four-app upgrade comparison](/posts/sixty-web-app-upgrades/). The benchmark script imported no OpenAdapt code and used its own confirmation query to score the 60 tasks. Silent errors were not independently measured.

**December 15, 2026.** We corrected the [Gemini replay experiment](/posts/the-500th-run/). Its replay check also scored its own work. We withdrew the silent-error claim and couldn't locate the original script.

**December 12, 2026.** We withdrew the [Kernel comparison](/posts/openadapt-kernel/#what-our-st-webagentbench-run-showed) because we had scored permission requests differently between groups. Rescoring both groups under the same rule gave 10 silent errors in 44 tasks with browser checks and 10 without.

[Browse the archive](/archive/) or [subscribe by RSS](/index.xml). To try OpenAdapt on your own computer, [download the app](https://openadapt.ai/download) or follow the [documentation](https://docs.openadapt.ai).
