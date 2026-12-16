---
title: "OpenAdapt vs. Power Automate: which for screen-only entry?"
date: 2026-08-26
lastmod: 2026-12-16
draft: false
hiddenInHomeList: true
canonicalURL: "https://openadapt.ai/compare/power-automate"
author: "Richard Abrich"
tags: ["comparison", "power-automate", "rpa", "gui-automation"]
description: "Power Automate moves the referral right up to the EMR form, then a person types it in. What OpenAdapt adds at that last step, and when to skip it."
faq:
  - q: "Can Power Automate automate a desktop app with no connector?"
    a: "Yes. Power Automate for desktop records mouse and keyboard activity against the app's UI elements and turns it into desktop and browser actions, using UI Automation or MSAA selectors."
  - q: "How much does Power Automate cost?"
    a: "Microsoft listed Process at $150 per bot a month and Hosted Process at $215 per bot a month, paid yearly. Premium, per user, was $15 a month when we checked on 2026-10-09."
  - q: "Does OpenAdapt have a Power Automate connector?"
    a: "No. A desktop flow can start an OpenAdapt run with the Run application action, wait for it, and route the result, for example by posting stopped runs to Teams."
  - q: "Should I use OpenAdapt instead of a Power Automate connector?"
    a: "No. If a connector or API can make the change, use it. OpenAdapt is for the step that only happens on a screen."
thesis: "Keep Power Automate for the steps its connectors cover. OpenAdapt can enter the approved values on screen and check the result in the app."
audience: "business"
post_type: "comparison"
---

If your clinic uses Microsoft 365, a cloud flow can file a faxed referral in SharePoint and ask for approval in Teams. What if the electronic medical record (EMR) has no connector for entering the referral?

Keep the cloud flow. For the last step, you can build a desktop flow or use OpenAdapt to enter the approved values and check the saved referral.

## OpenAdapt vs. Power Automate at a glance

| | Power Automate | OpenAdapt |
|---|---|---|
| Best at | Moving data between Microsoft 365 and other services through connectors | One screen-only entry step whose save needs checking |
| Screen automation | A [desktop flow](https://learn.microsoft.com/en-us/power-automate/desktop-flows/recording-flow) | An agent or a recorded workflow |
| Checking the save | The flow's author adds a check | Checks the saved fields in the app |
| After a possible double save | Up to the flow's author | Stops with "check the record" and doesn't retry |
| Unattended price | Process, $150 per bot a month, paid yearly ([pricing](https://www.microsoft.com/en-us/power-platform/products/power-automate/pricing)) | $0 for unlimited local workflows under the MIT license. [Compare hosted and managed plans](https://openadapt.ai/pricing). |

## What Power Automate already does well

Power Automate connects Outlook, Excel, Dataverse, Teams and SharePoint. For a Windows app without a connector, its [desktop recorder](https://learn.microsoft.com/en-us/power-automate/desktop-flows/recording-flow) captures the controls you use.

Microsoft's [pricing page](https://www.microsoft.com/en-us/power-platform/products/power-automate/pricing) listed these plans on 2026-10-09, all paid yearly:

| Plan | Price | Includes |
|---|---|---|
| Premium | $15 per user a month | Cloud flows; desktop flows while someone is signed in |
| Process | $150 per bot a month | Cloud flows; desktop flows that run on their own |
| Hosted Process | $215 per bot a month | Process, on a virtual machine Microsoft hosts |

## Where a connector stops

A desktop flow can fill out the EMR form. Decide how you'll check the result. Our [clinical record tests](/posts/silent-wrong-action/) compared what agents reported with what they saved.

## What OpenAdapt adds at that step

Configure and test [local masking](https://docs.openadapt.ai/security/data-handling/) with synthetic records first. Cloud Self-Serve supports non-regulated test data only. For regulated work, arrange a reviewed local or VPC deployment.

OpenAdapt checks the patient before typing. It waits for approval when your rules require it. Once the form closes, it looks for errors and compares the saved values with the approved referral. If staff would reopen the chart, OpenAdapt can do that too.

## The same referral, step by step

| Step | Who handles it |
|---|---|
| File the fax and request approval | Power Automate |
| Enter the referral and check the chart | OpenAdapt |
| Review a mismatch or an uncertain save | Staff, before anyone retries |

A [UCSF study (2020)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7660949/) and an [NHS case study (2024)](https://www.hfma.org.uk/system/files/2024-04/Using%20digital%20technologies%20to%20process%20admin%20tasks%20Case%20Study%20v7.pdf) put manual processing at about 10 to 12 minutes per referral. We haven't measured how much time this setup saves. Include staff review time in your estimate.

## How the two connect

OpenAdapt doesn't have a Power Automate connector. A desktop flow can use [Run application](https://learn.microsoft.com/en-us/power-automate/desktop-flows/actions-reference/system) to start OpenAdapt and wait for its report. Route cases that need review to staff in Teams. Don't retry if you can't confirm whether the referral saved.

## When Power Automate is the better choice

If a connector can enter the referral or your desktop flow already checks the chart, keep it. You don't need another tool for that step.

## FAQ

### Can Power Automate automate a desktop app with no connector?

Yes. Power Automate for desktop records mouse and keyboard activity against the app's UI elements and turns it into desktop and browser actions, using UI Automation or MSAA selectors.

### How much does Power Automate cost?

On Microsoft's pricing page, Process was $150 per bot a month and Hosted Process $215 per bot a month, paid yearly. Premium, per user, was listed at $15 a month on our 2026-10-09 check.

### Does OpenAdapt have a Power Automate connector?

No. A desktop flow can start an OpenAdapt run with the Run application action, wait for it, and route the result, for example by posting stopped runs to Teams.

### Should I use OpenAdapt instead of a Power Automate connector?

No. If a connector or API can make the change, use it. OpenAdapt is for the step that only happens on a screen.
