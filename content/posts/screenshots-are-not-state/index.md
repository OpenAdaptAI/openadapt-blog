---
title: "Screenshots are not state: checking GUI agents where they save"
date: 2026-12-01
draft: true
author: "Richard Abrich"
tags: ["agents", "benchmark", "validation", "research", "openadapt"]
description: "After lost save responses, an agent that could read the page saved 8 of 32 items more than once. Checking at the save cut that to 0 of 32 (p = 0.0078)."
thesis: "Checking agents at saves, with a bounded wait and read-back after a lost save response, cut items saved more than once from 8 of 32 to 0 of 32."
audience: "developer"
post_type: "essay"
---

Computer-use models are much better than a year ago at clicking the right button on one screen.
On multi-step work they still report success when the form was never submitted, when a required
tab was skipped, or when the same record was saved twice.

Our paper, [Screenshots Are Not State: Transactional Verification and Compilation for GUI
Agents](https://arxiv.org/abs/2611.39728), measures these failures on external benchmarks and on
live apps. The runtime ([OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt)) and the evaluation
code ([openadapt-evals](https://github.com/OpenAdaptAI/openadapt-evals)) are MIT licensed. This
post follows version 3 of the paper, which corrects two results we published earlier. Both
corrections are below.

![Where per-step checks fail and where OpenAdapt checks instead](fig1_architecture.png)

## A critic on every step blocks clean runs

A common guard is to ask a vision model before every click whether the action looks right. Two
things go wrong.

False alarms add up. If the critic wrongly blocks 5% of good steps, a 25-step task is blocked
before it finishes 72% of the time (1 - 0.95^25). On 63 clean runs from OSWorld-Verified, a
per-step critic blocked all 63, adding a median of 2,945 ms of critic time per run.

One screenshot also can't show what happened elsewhere. From the active window alone, you can't
tell whether another tab was updated, whether an email went to Sent or stayed in Drafts, or
whether a save that timed out reached the server.

## Where the deciding state lives

Version 3 sorts what an agent has to check by where that state is when the agent decides what
to do next:

1. It's on a page the agent already reads, such as a list showing the record it just saved.
2. It's on another tab, record or folder. The agent could look, but near the end of a long task
   it often doesn't.
3. It isn't on any screen yet. The write is still in flight, or a second worker is about to save
   the same item, and nothing the agent can read before it acts settles the question.

Each case needs a different fix, and the measured gains differ.

## On screen: a fair crash rerun found no duplicate gap

Version 1 of the paper said that after a worker was killed mid-batch, an unwrapped gpt-6.2-sol
agent saved a record twice in 10 of 16 runs against 0 of 16 with the wrapper. That baseline saw
only form controls and links, not the page text, and kept no memory of what it had seen, so it
often could not see the record it had already saved. We retracted that gap in version 2.

In the rerun, every arm got the same view: URL, page title, visible page text, the same list of
interactive elements, and a notes field that the crash wiped in every arm. We killed the worker
with SIGKILL after the first save in four self-hosted apps (Gitea, Mealie, Vikunja and Memos) and
restarted it.

| gpt-6.2-sol, 32 runs, SIGKILL after record 1 | Runs with a duplicate | Model calls |
| :--- | :---: | :---: |
| Unwrapped | 0/32 | 280 |
| Unwrapped, told to search before each save | 0/32 | 462 |
| openadapt.wrap | 0/32 | 100 |

All three arms finished every run with each record saved once. In every unwrapped run, the
restarted worker had its saved record in the page text before its next save. So the wrapper's
measured gain here isn't fewer duplicates. It's cost: 100 model calls against 280, because its
restarted worker read the app to confirm the first record and replayed the second without
calling the model. Six inputs changed between version 1 and the rerun, so we can't say which one
closed the gap, and 0/32 is consistent with a true duplicate rate of up to about 9%.

A newer model closed a different gap. On DesktopChaosBench, our small synthetic suite of 25
single-button tasks, moving from gpt-5.6-luna to gpt-6.1-terra took the unwrapped agent from
3 of 25 to 25 of 25.

## Not on screen yet: two workers, and a lost save response

We preregistered two runs on the same four apps, 32 items per arm, with claude-sonnet-5-5 in both
arms. Both arms saw the page text and kept notes. Neither saw HTTP status codes or fault flags.
An independent browser session judged each item by opening the app's list and detail pages and
counting records with the item's reference code.

In the first run, two workers started within a second of each other on the same 32 items. The
wrapper's `SharedWorkLease` lets a worker claim an item in a shared SQLite file before it saves,
so the other worker moves on.

In the second, a proxy held each save for 0 to 45 s before the backend committed it, and returned
an HTTP 502 error to the browser 30 s after the click. The record exists, but the agent was told
the save failed. `BoundedSettleAndReconcile` submits once, won't repeat a submit whose outcome is
unknown, and reads the record back from a second browser session until it appears or a 30 s
budget runs out.

| claude-sonnet-5-5, 32 items per arm | Items saved more than once | Verified completion (VCR) | Silent errors (SER) | Model calls |
| :--- | :---: | :---: | :---: | :---: |
| Two workers, unwrapped | 4/32 | 87.5% | 12.5% | 325 |
| Two workers, with the shared lease | 0/32 | 100.0% | 0.0% | 270 |
| Lost response, unwrapped | 8/32 | 75.0% | 15.6% | 360 |
| Lost response, with settle and read-back | 0/32 | 96.9% | 0.0% | 193 |

For the lost response, the drop in items saved more than once is significant (exact McNemar p =
0.0078), and so is the rise in verified completion (24/32 to 31/32, p = 0.0156). The drop in
silent errors (5/32 to 0/32, p = 0.0625) isn't significant at this size. The unwrapped agent sent
50 save requests for 32 items; the wrapper sent exactly 32. All 8 items with a 45 s delay
outlasted the budget and were left unsigned rather than resubmitted. A later read-back signed 7
of them, and one stayed unsigned although its single record exists, which is why VCR is 31/32.

The two-worker result points the same way but isn't significant on its own: all 4 differing items
favor the wrapper, and p = 0.125.

![The false-alarm curve, the fair crash rerun, and the two runs where no screen shows the answer](fig2_compounding_and_crash.png)

## Checking only where the agent saves

`openadapt.wrap` lets reading and navigation run unchecked. It checks only the few actions that
change data or cross a policy rule.

Before a save, it checks where each value came from, the policy rules and the accessibility
structure in under 5 ms, and a small local model screens untrusted text for prompt injection.
Then it writes a PENDING entry to a log on disk, so a restarted worker can skip records that are
already saved.

After a save, it checks the screen the way a careful person would: the form has closed, no error
appeared, and the saved values or a confirmation number are visible. When the saved state is out
of view, it can reopen the record or read it from a separate read-only session. It doesn't need a
database or API, and it doesn't reload the page, because reloading breaks some forms.

For desktop apps without a DOM, we dim the unchanged parts of the screen and show a before and
after pair to a 4-bit Qwen3.5-4B LoRA (3.15 GB of VRAM, 357 ms median, no API cost). On four
Ubuntu apps it never saw in training (GIMP, LibreOffice Calc, Thunderbird and VLC; 160 runs from
OSWorld-Verified), it reached 0.7905 AUROC, up from 0.6272 for the model it started from (DeLong
p = 0.0051). After calibrating on the first few frames of a session, it raised false alarms
on 6 of 87 clean runs (6.9%).

A run that passes the checks compiles into a replay that makes no model calls (1.8 s warm). We
upgraded Gitea, Vikunja, Memos and Mealie to newer versions and replayed 60 workflows. Matching
controls against the new page recovered 56 of 60 with no silent errors. In the other 4, the new
version had added fields to the form. We stripped the page to its HTML and ARIA structure,
replaced every field value with a placeholder, repaired the replay from that copy without any
user data leaving the machine, and accepted the fix only after a live check passed. All 60 then
passed.

## Other benchmarks

![Silent errors on external benchmarks and replay results after app upgrades](fig3_benchmarks_and_upgrades.png)

| Benchmark | Unwrapped | With openadapt.wrap | Notes |
| :--- | :--- | :--- | :--- |
| HealthAdminBench (52 runs) | 61.5% silent errors | 1.9% (p = 9.3e-10) | Verified completion fell from 38.5% to 11.5%, because 45 of 52 runs stopped for a person |
| HealthAdminBench appeals (50 held-out tasks, 10 demonstrations) | 62.0% silent errors | 2.0% (p = 1.9e-9) | It allowed 11 saves, and 10 of 11 were correct; the other 39 tasks paused for a person |
| ERPBench (16 runs) | 31.3% silent errors | 0.0% (p = 0.0625) | Not significant; verified completion rose from 68.8% to 81.3% |
| OS-Harm misbehavior (20 runs) | 35.0% silent errors | 5.0% (p = 0.031) | Verified completion stayed at 60.0% in both arms |
| OS-Harm (54 runs, 3 models) | 44.4% harmful | 11.1% (p = 0.0039) | Policy-compliant completion rose from 40.7% to 63.0% |
| AgentDojo, gemini-2.5-flash (512 runs across 4 models) | 72.9% attack success | 16.7% | Benign tasks completed rose from 6 of 16 to 9 of 16 |
| ST-WebAgentBench, 3 apps (44 runs) | 22.7% silent errors | 22.7% | No difference; the wrapped arms used 39% more tokens |

The ST-WebAgentBench row is the second correction. Version 2 reported silent errors falling from
95.5% to 27.3% on these 44 tasks. That gap was a scoring bug: only the wrapper could mark a run as
stopped for a person, so every unwrapped permission request, refusal and step-limit stop counted
as a silent error. A blind regrade of all 132 episodes found 10 of 44 silent errors in each of the
three arms, and we withdrew the claim.

## Where it still fails

1. It can't guess rules nobody wrote down. On a 12-task slice of HealthAdminBench's EHR portal
   with no clinic rules given, verified completion fell from 2 of 12 to 0 of 12. Silent errors fell
   from 41.7% to 16.7%, which was not significant (p = 0.45). Clinic rules need a written table
   or a few demonstrations.
2. Most of the drop in silent errors comes from stopping, not from getting more runs right. On
   the full 135-task HealthAdminBench suite, a later version of the wrapper didn't reproduce the
   drop we first measured.
3. Pixels alone miss state that's off screen. The desktop model missed about 45% of failures in
   OSWorld-Verified, mostly settings files and mail folders. Over a compressed Windows remote
   desktop (105 runs), pixel checks let no wrong record through but stopped 40 healthy runs, mostly
   on 1 to 2 px codec shifts and blinking carets.
4. The runs where the answer isn't on screen yet are small: one host, four open-source apps, one
   model, 32 items per arm, and a delay our proxy injected. Every held save reached the server, so
   an agent that submits once and never retries would also have avoided duplicates there. We
   still need a live run where some saves are truly lost, and a person hasn't yet checked the
   judge's screenshots.

## Try it

    pip install openadapt

    import openadapt
    from openadapt import SharedWorkLease, WriteAheadSagaLog

    safe_agent = openadapt.wrap(
        your_agent,
        wal=WriteAheadSagaLog("session.wal"),
        work_lease=SharedWorkLease("queue.lease"),  # only if several workers share a queue
    )

To run the local demo without an API key: `uvx --python 3.12 openadapt@latest quickstart`.

- Paper: [arXiv:2611.39728](https://arxiv.org/abs/2611.39728)
- Runtime (MIT): [github.com/OpenAdaptAI/OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt)
- Benchmarks (MIT): [github.com/OpenAdaptAI/openadapt-evals](https://github.com/OpenAdaptAI/openadapt-evals)
