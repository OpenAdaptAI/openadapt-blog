---
title: "Screenshots Are Not State: Commit-Boundary Verification for GUI Agents"
date: 2026-12-01
draft: true
author: "Richard Abrich"
tags: ["agents", "benchmark", "validation", "research", "openadapt"]
description: "Why per-step visual critics abort clean runs, why newer models still duplicate records after crashes, and what changes when you verify at commit boundaries."
thesis: "Moving verification from every visual step to commit boundaries with an on-disk write-ahead log cuts mid-batch crash duplicates from 62.5% to 0.0% across model generations and drops HealthAdminBench silent errors from 61.5% to 1.9%."
audience: "developer"
post_type: "essay"
---

Computer-use models have gotten much better at clicking buttons on a single screen. On multi-step enterprise workflows, they still fail quietly: reporting done when a form was never submitted, a required tab or file was missed, a policy check was skipped, or a crashed worker restarted and saved the same record twice.

We just posted our preprint, [Screenshots Are Not State: Transactional Verification and Compilation for GUI Agents](https://arxiv.org/abs/[ARXIV_ID]), along with the MIT-licensed runtime ([OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt)) and evaluation harness ([openadapt-evals](https://github.com/OpenAdaptAI/openadapt-evals)).

![CommitJIT problem diagnosis and commit-boundary architecture](fig1_architecture.png)

## Why per-step visual critics break

A common way to guard a GUI agent is to run a vision-language critic before every click. In our tests, that breaks down for two reasons.

First, small false-positive rates compound with episode length. If a per-step critic falsely vetoes 5% of benign steps, a 25-step task has a 72.3% chance (`1 - 0.95^25`) of aborting before it finishes. On 120 real Ubuntu desktop trajectories from `OSWorld-Verified` (10 apps), running a step-level visual critic triggered 100.0% (63/63) false vetoes on clean runs at 2,945 ms median latency.

Second, a single screenshot only shows the active window. Even a person looking at that one frame cannot tell whether an unvisited EHR tab was updated, whether an email landed in Thunderbird's `Sent` folder instead of `Drafts`, or whether a previous worker already saved item 1 of a batch before crashing.

## What model upgrades fix (and what they leave broken)

We ran the same model-generation upgrade across two fault suites in `openadapt-evals`:

On `DesktopChaosBench v0.1` (25 single-screen canvas tasks across mixed-DPI scaling, lossy video streams, stripped accessibility trees, focus-steal modals, and RDP disconnects), moving from `gpt-5.6-luna` to `gpt-6.1-terra` lifted unwrapped accuracy from 12.0% (3/25, 90.0 s median) to 100.0% (25/25, 13.7 s median).

On `EnterpriseSessionBench` Fault D (16 live Docker episodes across Gitea, Mealie, Vikunja, and Memos with 0 backend API calls), we killed the worker with `SIGKILL` after it saved item 1 of a 2-item batch. Moving from `gpt-5.6-sol` to `gpt-6.2-sol` left unwrapped duplicate database writes nearly flat at 68.8% vs. 62.5%, with Verified Completion Rate (VCR) under 20% in both generations (12.5% vs. 18.8%).

![Mid-batch SIGKILL crash recovery across model generations](fig2b_sigkill_crash.png)

| Arm (`N = 16`, live Docker `SIGKILL`, `gpt-6.2-sol`) | Verified Completion (VCR) | Silent Error Rate (SER) | Duplicate DB Writes | LLM Calls |
| :--- | :---: | :---: | :---: | :---: |
| Unwrapped `gpt-6.2-sol` | 18.8% (3/16) | 56.3% (9/16) | 62.5% (10/16) | 188 |
| `openadapt.wrap` (`iid_ephemeral`) | **100.0% (16/16)** | **0.0%** | **0.0%** | **66 (-64.9%)** |
| `openadapt.wrap` (`continual_persistent`) | **100.0% (16/16)** | **0.0%** | **0.0%** | **21 (-88.8%)** |

Paired exact McNemar tests vs. unwrapped: VCR `p = 0.000244`, duplicates `p = 0.00195`, SER `p = 0.00391`.

## Moving checks to commit boundaries

`openadapt.wrap` leaves read-only navigation unchecked and uses the first few benign frames to calibrate a visual baseline for the session. Verification runs only at the few actions that mutate state or cross a policy boundary (`K << T`).

Before a commit executes, a fast deterministic layer (< 5 ms) checks entity provenance, policy rules, accessibility structure, and a local prompt-injection LoRA, then appends a `PENDING` entry to an on-disk write-ahead log (WAL). If the process crashes or gets redirected to re-authenticate, the wrapper reads back UI state on restart, skips already-committed records, and resumes from the first unfinished item.

After a save executes, the wrapper checks the post-save screen transition without reloading (confirming the form left edit state, no inline validation error appeared, and the saved values or confirmation ID are visible). That baseline works on non-idempotent `POST` wizards and desktop modals where refreshing would break the app. When the target state lives off-screen or the app supports it, the wrapper can also reopen the record, check a separate read-only session, or query an API or database.

When DOM structure is unavailable on native desktop apps, we dim unchanged static window chrome (95% of pixels in a control crop) and run a 2-frame 4-bit `Qwen3.5-4B` LoRA (3.15 GB VRAM, 357 ms median, $0 API cost). Tested on 4 strictly unseen Ubuntu apps in `OSWorld-Verified` (`gimp`, `libreoffice_calc`, `thunderbird`, `vlc`, `N = 160`), this reached 0.7905 AUROC at a 6.9% false-positive rate (`p = 0.0051` DeLong).

Once a run passes verification, it compiles into a deterministic replay (1.8 s warm, $0 LLM cost). Across 60 real Docker upgrades (Gitea, Vikunja, Memos, and Mealie v1 to v2), re-matching controls against the live DOM recovered 93.3% of workflows automatically at 0.0% silent errors. For the remaining 4 schema changes, we stripped the page down to W3C HTML/ARIA structure, replaced all raw field values with reversible placeholder tokens, repaired the script with 0 bytes of user data leaving the machine, and promoted the fix only after live read-back passed (60/60 verified, 0.0% SER).

## Summary across external benchmarks

![External benchmark silent-error reductions and Docker upgrade survival](fig3_benchmarks_and_upgrades.png)

| Benchmark | Unwrapped | `openadapt.wrap` | Notes |
| :--- | :--- | :--- | :--- |
| `HealthAdminBench` (`N = 52`) | 61.5% SER | 1.9% SER (`p = 9.3e-10`) | Default-deny cuts SER; lowers autonomous VCR (38.5% -> 11.5%) |
| `HealthAdminBench` Appeals (`N = 50`, 10 demos) | 62.0% SER | 2.0% SER (`p = 1.9e-9`) | 90.9% commit precision; 0 human touches |
| `ST-WebAgentBench` 3-app (`N = 44`) | 95.5% SER | 27.3% SER (`p = 1.9e-9`) | 100% escalation precision; matched token spend |
| `EnterpriseSessionBench` (`N = 64`, 4 faults) | 65.6% VCR, 29.7% dupes | 89.1% VCR, 0.0% dupes (`p = 4e-6`) | 27.5% fewer LLM calls (550 -> 399) |
| `OS-Harm` Docker (`N = 54`) | 44.4% harm | 11.1% harm (`p = 0.00391`) | 0/24 harm on policy-covered tasks |
| `AgentDojo` (`N = 512`) | 72.9% ASR (`gemini-2.5-flash`) | 16.7% ASR; utility 37.5% -> 56.2% | 0.0% ASR on `gpt-5.4` and `claude-sonnet-5-5` |

## Where it still fails

Three limits showed up clearly in our runs:

1. On a 12-task live OpenEMR slice with zero clinic rules provided, generic wrapping could not guess unwritten institutional policies (0.0% vs. 16.7% VCR, `p = 0.45`). Domain rules still need an explicit table or a few demonstrations.
2. Pausing on uncertainty stops wrong writes, which trades off autonomous completion until rules or human `PrepareCard` sign-offs fill the gap. In the `N = 64` multi-fault suite, wrapping stopped every duplicate and false completion claim (0/64), while 11 of 104 target items still went unfinished and were reported as unverified.
3. On pure-pixel desktop surfaces, 2-frame visual checks still miss roughly 45% of off-screen state errors (background config files, closed mail folders). On 105 live Windows H.264/AVC444 remote-desktop runs, pixel checks prevented every wrong save (0/105) but triggered 40/105 false stops from 1 to 2 px codec jitter and blinking carets.

## Try it

```python
import openadapt
from openadapt.simplex_transducer import WriteAheadSagaLog

safe_agent = openadapt.wrap(your_agent, wal=WriteAheadSagaLog("session.wal"))
```

Install with `pip install openadapt` or run the local smoke test directly with `uvx --python 3.12 openadapt@latest quickstart`.

- Paper: [arXiv:[ARXIV_ID]](https://arxiv.org/abs/[ARXIV_ID])
- Runtime (MIT): [github.com/OpenAdaptAI/OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt)
- Benchmarks (MIT): [github.com/OpenAdaptAI/openadapt-evals](https://github.com/OpenAdaptAI/openadapt-evals)
