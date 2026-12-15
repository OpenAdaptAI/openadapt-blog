---
title: "Reviewing uncertain agent writes from browser, desktop, or phone"
date: 2026-11-16
draft: false
author: "Richard Abrich"
tags: ["automation", "agents", "safety", "validation", "openemr", "openadapt-flow"]
description: "Stopping an uncertain write helps your team only if someone can review and clear that hold in seconds without exposing private records."
thesis: "An automation that stops on uncertainty works in daily operations only when staff can inspect the staged form and decide in seconds inside their own data boundary."
audience: "practitioner"
post_type: "essay"
---

When an automated workflow stops before clicking Save, someone on your team still has to finish the job. If clearing that hold means opening SSH or digging through JSON logs to retype twelve fields, staff won't keep the check on for a week. They'll disable it or rubber-stamp every prompt.

Stopping before a bad write only works if the right person can inspect the staged form in seconds with enough proof to decide, while sensitive records stay on the machine that owns them.

We've built four sign-off surfaces on the same verification engine: a Chrome extension in the operator's active tab, a desktop app paired with a phone card, a multi-office web queue, plus a CLI and MCP server for engineering teams.

## Why false alarms break human review

Alert fatigue breaks human review faster than bad UI. If an agent pauses on every second form just to be cautious, a busy intake coordinator won't read the warning twice and starts clicking Approve by muscle memory.

How the engine checks a record changes how often it bothers a person. In our zero-leak Stanford `HealthAdminBench` runs across 24 paired tasks, reloading the active browser tab mid-workflow wiped out unsaved form state and drove false escalations to 20.8% (5 of 24). Opening a separate background tab to read the saved state back cut false escalations 5x to 4.2% (1 of 24) and lifted verified completion from 41.7% (10 of 24) unwrapped to 45.8% (11 of 24). When false alarms drop, a review card usually points to something that needs a human call.

## Two kinds of stops

OpenAdapt separates holds into two states so the reviewer knows right away whether the database was touched and doesn't have to guess if retrying is safe.

| Stop state | Plain label | What happened in the target app | What the reviewer does next |
|---|---|---|---|
| Before clicking submit | Stopped before saving | Identity, policy, or field anchors didn't match before the save ran. Zero writes occurred. | Inspect the staged form; fix the mismatch or reject the run before continuing. |
| After submit started | Check the record | A save started, and the app showed an unexpected warning or lost the reply. The engine never retries on its own. | Check the target system first so you don't create a duplicate record, then mark the outcome. |

Both states showed up in our October 2026 synthetic referral tests in OpenEMR. On referral 4 of our 29-step compiled workflow, OpenEMR flagged an existing patient who might be the same person. In another synthetic run on October 11, 2026, a referral arrived for Rosa Delgado born `1958-03-22` while OpenEMR listed a Rosa Delgado born `1958-03-27`.

Clicking past that warning creates a duplicate chart, and retrying after a timeout can submit the same claim twice. Stopping before confirmation left the decision to a person; a separate database read confirmed zero duplicate charts were created, and the engine wrote a signed Ed25519 receipt for the stop.

## Four sign-off surfaces and their privacy boundaries

A front-desk clinic coordinator works in Chrome while an IT admin runs Windows apps over remote desktop; an operations lead oversees several clinics, and an engineer runs headless Python agents from a terminal. Here's how the four surfaces split that work:

| Surface | Best fit | How the operator reviews | Where sensitive data stays |
|---|---|---|---|
| Chrome Co-Pilot | Single-operator browser portals | Fields stage inside the active Chrome tab; the user clicks Submit | Inside the local browser session with zero PHI egress |
| OpenAdapt Desktop and phone | Local Windows, macOS, Linux, RDP, or Citrix | Desktop hold view or paired phone card with swipe and 5-second undo | Full run record stays on the controlled workstation |
| OpenAdapt Cloud `/prepare` | Multi-office operations and shared queues | Stacked browser cards showing staged screenshots across sites | Hosted browsers for non-regulated test data, or your own host |
| CLI and MCP (`openadapt wrap`, `openadapt agent serve`) | Headless agents (Claude Code, Codex, Cursor) | Terminal prompts with signed approval grants and structured stop states | Local machine or customer VPC; receipts carry zero record values |

### 1. Chrome Co-Pilot for active browser tabs

If staff already have the EHR or payer portal open in Chrome, spinning up a separate virtual machine gets in the way. You can install OpenAdapt Co-Pilot from [the download page](https://openadapt.ai/download) in about 60 seconds with no command-line setup.

Co-Pilot runs in Stage-Only mode inside your existing Chrome session. It fills the form in front of you and stops at Submit. Because everything stays in the authenticated tab on that workstation, zero patient health information leaves the machine and IT doesn't have to provision a new service account. You check the highlighted fields, fix any fax OCR typo, then click Save.

### 2. OpenAdapt Desktop with paired phone swipe sign-off

Many healthcare and insurance workflows run inside native Windows apps, macOS tools, or pixel-only Citrix and Windows RDP sessions. [OpenAdapt Desktop](https://openadapt.ai/download) records and runs those workflows on a machine you control.

By default, every write waits for a person. Each pending save appears on the desktop or a paired phone as a card showing a screenshot of the filled form. Swipe right to save, or swipe left to stop with zero writes.

After a right swipe, a 5-second undo window gives you time to cancel before the click fires. If a step can't be undone once submitted, the phone card requires matching a record detail and holding the button down instead of swiping. Once a workflow passes readiness testing with a separate read-only record check, you can switch it to ask only when a check fails; repeated stops flip it back to asking every time.

### 3. OpenAdapt Cloud `/prepare` for multi-office queues

When one operations lead covers intake or vendor billing across several offices, walking over to each workstation doesn't scale. OpenAdapt Cloud provides a stacked sign-off queue at `/prepare`, which you can try with synthetic records in [the interactive `/prepare` demo](https://app.openadapt.ai/prepare?demo=1).

Pending holds across your team stack in one list with the stop reason, such as two near-identical vendor names in an ERP dropdown (`0.52` vs `0.49`). Reviewers work through the stack one card at a time. For non-regulated test data, Cloud Self-Serve includes 100 free hosted runs per month, then $0.05 per run. [Compare plans](https://openadapt.ai/pricing).

A hosted run counts toward your allowance when it reaches a recorded result, including a stop for review. Failed runs and requests refused before execution do not count.

For patient or member records, run `openadapt connect --token <token>` on your own Windows, Linux, or VPC host so credentials and PHI stay inside your network while signed Ed25519 receipts sync to the workspace.

### 4. CLI and MCP for developer-run agents

Engineering teams running Claude Code, Codex, Cursor, or custom Python agents can't click through every test run. They also can't let an agent retry failed writes blindly. On Flow 4.2.0, prepare a [JSON task](https://github.com/OpenAdaptAI/OpenAdapt/blob/openadapt-flow-v4.2.0/packages/flow/docs/WRAP.md) with a `note` input and a test account. The agent must use the supplied MCP tools. Attend the first run because it can save a record.

```bash
# Expose approved compiled workflows as MCP tools for Claude Code
claude mcp add openadapt -- uvx --python 3.12 openadapt agent serve --allow-run

# Wrap an existing script or browser agent at the write boundary
openadapt wrap --task task.json --param note="Synthetic follow-up" --person "Your Name" -- python agent.py
```

See [the wrapper setup](/posts/openadapt-kernel/#wrap-an-existing-browser-agent) for installation and browser options.

With `openadapt agent serve --allow-run`, your assistant picks the input values and calls an approved compiled program by name. The program enters the fields with zero model calls, checks identity before typing, then verifies the saved state and returns a structured status. On a stop, the tool call won't report success and doesn't retry on its own. Operators can also sign a cryptographic grant letting a named agent approve specific low-risk saves while keeping high-impact writes behind human review.

## Pick the surface where staff already work

Match the review surface to where the reviewer already sits: Co-Pilot in Chrome, Desktop and phone cards on local workstations, `/prepare` for multi-site queues, or `openadapt wrap` for Python agents. Every approved or stopped run writes a signed receipt you can verify offline without exposing patient fields.
