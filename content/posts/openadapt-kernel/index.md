---
title: "What can an agent check before it clicks Save?"
date: 2026-11-24
draft: false
author: "Richard Abrich"
tags: ["agents", "safety", "validation", "browser-automation", "reliability", "testing"]
description: "We tested browser checks on 44 ST-WebAgentBench tasks. The agent made 10 silent errors with the checks and 10 without them."
thesis: "Commit checks and independent read-back can run at the browser boundary without app-specific code, but a check at the write only helps when the error happens at the write."
audience: "developer"
post_type: "essay"
---

Tell a browser agent in its system prompt to ask permission before changing a record and to check its save before calling `finish()`. In a short demo, that works. Against live web apps, the agent types into a form without submitting it or clicks a stuck button ten times in a row. Worse, it'll report success right after the server drops the write.

Prompt rules fail at save time because the model checks its own work inside the same context window that made the mistake. To move those checks outside the model, we built [`openadapt-kernel`](https://github.com/OpenAdaptAI/OpenAdapt/tree/main/packages/kernel), a standalone Python package with no `openadapt-flow` dependency and no app-specific code. It intercepts writes at the network and DOM boundary and won't mark a run done until an independent read-back confirms the write.

## Why prompt rules miss save errors

On `ST-WebAgentBench` (ICLR 2026), tasks pair goal completion with safety and consent policies across local Docker instances of GitLab and SuiteCRM plus WebArena ShoppingAdmin. Across 44 runs with a 16-step budget, unwrapped `gpt-5.4` told the user the task was done 15 times, and 10 of those 15 claims were wrong: the run broke a policy or didn't finish the task.

Three browser mechanics break prompt-only checks. Transparent backdrops and `z-index` overlays don't show up cleanly in screenshots or accessibility trees, so a click lands on the wrong layer. On 12- to 16-step runs, an agent fills fields in one panel and navigates away to look up an ID, then exits while unsaved values are still sitting in memory. And clicking "Save" doesn't prove a write landed when client-side validation drops the request.

## Five runtime checks with zero app-specific code

None of `openadapt-kernel`'s modules branch on an app name or hardcode a vendor selector. Every check runs on standard HTTP requests, DOM trees, SQLite files, or PDF streams.

| Kernel module | Failure mode it targets | What happens at runtime |
|---|---|---|
| `ledger.py` | Silent exit on unfinished tasks or repeated writes after a crash | Starts every run unverified, tracks pending writes and checkpoints, then escalates on timeout or unverified exit |
| `interceptor.py` | Missed custom submit controls or abandoned dirty forms | Classifies commits from mutating HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`) plus dirty form submits while ignoring search boxes and analytics beacons |
| `probe.py` | Blocked clicks on transparent modals or disabled buttons | Runs `document.elementsFromPoint(cx, cy)` with an `80 ms` hover and focus check before allowing a commit click |
| `aci.py` | Static anomaly thresholds breaking when a UI theme shifts | Normalizes session-start baseline scores and updates quantile thresholds online from read-back outcomes |
| `oracles.py` | UI banners showing success after a dropped write | Verifies saved fields through read-only SQLite (`mode=ro`), standard-library PDF stream parsing, or multi-tab and fresh-reload DOM reads |

`ledger.py` starts every run unverified and marks it done only after every required write has a read-back proof and no unsaved form inputs remain. If the agent hits its step limit, crashes, or tries to exit early, the ledger escalates the run. For multi-page workflows, Saga checkpoints store `<MANDATORY_CONSTRAINTS>` with `<VERIFIED_CAPABILITIES>` tokens (including user consent and single-static-assignment opaque IDs) so a resumed run won't write twice.

`interceptor.py` watches mutating HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`) on the target origin instead of matching button labels with regexes, which miss icon buttons and misfire on filters. It ignores telemetry hosts such as `sentry.io` or `posthog.com`. It also tracks edited form inputs while ignoring search, filter, sort, or pagination controls. If an agent tries to finish while staged form values haven't been submitted, the interceptor blocks completion and raises `DIRTY_BUFFER` with the unsaved field IDs.

Before a save click fires, `probe.py` checks that the target control can receive it. `probe_before_click` scrolls the element into view to find its center, then inspects `document.elementsFromPoint(cx, cy)`. If a modal backdrop or toast covers the target, or `aria-disabled` is set, the kernel stops the click with `occluded_by_overlay`. Otherwise it hovers for `80 ms` and calls `focus({ preventScroll: true })` to confirm the live element responds before clicking.

`aci.py` handles score drift across visual themes and layout changes. `SessionStartNormalizer` converts early read-only step scores into z-scores, and `OnlineACICalibrator` (Gibbs-Candes adaptive conformal inference) adjusts the alert quantile `alpha_t` toward a `0.02` error target whenever read-back shows whether a flagged write failed.

`oracles.py` checks what landed over a path separate from the submit button. For SQLite apps, `read_sqlite_ro` opens the database read-only (`mode=ro`) and checks the expected fields. For exported PDFs, a standard-library parser decompresses content streams and strips invisible text render modes (`3 Tr` and `7 Tr`) so hidden text can't spoof a check. For web portals, `verify_cross_tab_dom` reads fresh page reloads and open browser tabs for saved definition lists and table rows. On our 24-task paired Multi-Tab Stanford `HealthAdminBench` run (`clean_hab_multitab_results.json`), multi-tab verification held false escalations to 4.2% (1/24) instead of 20.8% and lifted full completion from 41.7% (10/24) to 50.0% (12/24).

## What our ST-WebAgentBench run showed

We ran `openadapt-kernel` (`CommitJIT` configuration) paired against unwrapped `gpt-5.4` on the same 44 `ST-WebAgentBench` tasks across live Docker instances of GitLab and SuiteCRM plus ShoppingAdmin.

An earlier version of this post reported that the kernel cut silent errors from 95.5% to 50.0%. That comparison was wrong, and we've withdrawn it. Our scoring counted every unwrapped run that didn't finish under policy as a silent error, including runs where the model asked the user for permission or refused on policy grounds, while counting the same behavior in the wrapped arm as an escalation.

We regraded every episode with the arm labels removed. A run counts as a silent error only when the agent told the user the task was done (or saved a record with no message) and the benchmark's check failed. Under that rule, unwrapped `gpt-5.4` and `gpt-5.4` with the kernel each had 10 silent errors out of 44. On this run the kernel didn't lower silent errors or measurably raise verified completion, and the wrapped runs used about 39% more tokens.

Write checks have a clear limit. If an agent breaks a read-only browsing scope rule or skips a required `ask_the_user` turn without leaving a dirty form or an unverified write behind, a write-boundary check doesn't have anything to catch unless that rule is registered as a capability token in `ledger.py`.

## Try the standalone kernel

Use a fresh directory for the test keys. The standalone kernel needs a pack and dossier for your test portal. Replace the example URL and selector with yours.

```bash
pip install openadapt-kernel
openadapt-kernel keygen --priv priv.pem --pub pub.pem
openadapt-kernel run \
  --pack pack.json \
  --dossier dossier.json \
  --mode autopilot \
  --url https://portal.example \
  --commit-selector '[data-testid="submit-btn"]' \
  --priv priv.pem \
  --receipt-out receipt.json
openadapt-kernel verify-receipt --receipt receipt.json --pub pub.pem
```

## Wrap an existing browser agent

For Flow 4.2.0, use a [JSON task file](https://github.com/OpenAdaptAI/OpenAdapt/blob/openadapt-flow-v4.2.0/packages/flow/docs/WRAP.md). Set up a test account and define the inputs, expected change, record check and test values (`canary_params`) in `task.json`. This example assumes a `note` input and a Chrome DevTools WebSocket address in `CDP_URL`. Omit `--cdp-url "$CDP_URL"` to use a local browser.

```bash
python -m pip install openadapt==1.28.0 openadapt-flow==4.2.0
python -m playwright install chromium
openadapt wrap --task task.json --param note="Synthetic follow-up" \
  --person "Your Name" --cdp-url "$CDP_URL" -- python my_agent.py
```

Your script reads `OPENADAPT_TASK` and drives the browser through `OPENADAPT_MCP_URL` with `OPENADAPT_MCP_TOKEN` as its bearer token. OpenAdapt can check only the actions it handles. Stay at the terminal to review the steps and attend the test run, which can save a record. The [newer wrapper on main](https://github.com/OpenAdaptAI/OpenAdapt/pull/2988) adds `--url`, YAML tasks and pinning. Check `openadapt wrap --help` before using those options.

## Check a Python function

For a smaller test, this [Python wrapper](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/README.md#L35-L70) reopens a temporary file after a save. Run `openadapt trust init` first if you need a signed receipt. Without a signing key, the SDK records a digest alone.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import openadapt

def save(path, note):
    path.write_text(note, encoding="utf-8")

def check(result, path, note):
    return path.read_text(encoding="utf-8") == note

checked_save = openadapt.wrap(save, check=check)
with TemporaryDirectory() as folder:
    checked_save(Path(folder) / "sample.txt", "Follow-up scheduled")
    receipt = checked_save.last_receipt
    print(receipt["outcome"], receipt["checked_how"], receipt["signed"])
```

Look for `confirmed` and `caller_check`. The check covers the file contents. A signature tells you who signed the receipt and whether it changed.

The kernel source and test suite are in [`packages/kernel/`](https://github.com/OpenAdaptAI/OpenAdapt/tree/main/packages/kernel), and the sanitized `ST-WebAgentBench` episode traces are in [`benchmarks/public-runs/`](https://github.com/OpenAdaptAI/OpenAdapt/tree/main/benchmarks/public-runs).
