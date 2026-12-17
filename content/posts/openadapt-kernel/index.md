---
title: "What can an agent check before it clicks Save?"
date: 2026-11-24
lastmod: 2026-12-16
draft: false
author: "Richard Abrich"
tags: ["benchmark", "agents", "safety", "validation", "browser-automation", "reliability", "testing"]
description: "We rescored GPT-5.4 on ST-WebAgentBench after finding that we had treated requests for permission differently between groups."
thesis: "Browser checks increased token use without reducing the number of silent errors in this experiment."
audience: "developer"
post_type: "essay"
---

The agent made 10 silent errors in 44 tasks with browser checks and 10 without them. The checks increased token use by 39%.

## What our ST-WebAgentBench run showed

We gave GPT-5.4 the same tasks in GitLab, SuiteCRM and ShoppingAdmin, once alone and once with [OpenAdapt Kernel](https://github.com/OpenAdaptAI/OpenAdapt/tree/main/packages/kernel). The tasks included rules about what the agent could change and when it needed permission.

**Correction, December 12, 2026.** We withdrew our original comparison. We counted a request for permission as a silent error when the agent ran alone and as a request for review when the checks were on.

We removed the group labels and rescored the runs. We counted a silent error when the agent reported success but failed the task or broke a policy. Asking for permission didn't count as success. The [corrected counts](https://github.com/OpenAdaptAI/openadapt-evals/blob/090365672898c1e73529d21b221b984b5d6dad6e/docs/eval_results/screenshots_are_not_state/headline_counts.json) show the same number of silent errors in both groups.

The groups [shared application state](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/benchmarks/public-runs/README.md#L92-L96). We can't rule out an effect from changes left by the other group. These counts describe the original GPT-5.4 runs. The later test used a different model and separate app instances.

A browser check can spot a form the agent filled out and left unsaved. It doesn't know which pages the agent has permission to visit. Unless the workflow specifies which pages the agent may open, checking the Save button won't catch that mistake.

## How the browser checks work

{{< study-figure >}}

| Kernel module | Failure mode it targets | What happens at runtime |
|---|---|---|
| `ledger.py` | Silent exit on unfinished tasks or repeated writes after a crash | Starts every run unverified, tracks pending writes and checkpoints, then escalates on timeout or unverified exit |
| `interceptor.py` | Missed custom submit controls or abandoned dirty forms | Classifies commits from mutating HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`) plus dirty form submits while ignoring search boxes and analytics beacons |
| `probe.py` | Blocked clicks on transparent modals or disabled buttons | Runs `document.elementsFromPoint(cx, cy)` with an `80 ms` hover and focus check before allowing a commit click |
| `aci.py` | Static anomaly thresholds breaking when a UI theme shifts | Normalizes session-start baseline scores and updates quantile thresholds online from read-back outcomes |
| `oracles.py` | UI banners showing success after a dropped write | Verifies saved fields through read-only SQLite (`mode=ro`), standard-library PDF stream parsing, or multi-tab and fresh-reload DOM reads |

A form can look complete even if the user hasn't submitted it. The interceptor tracks edits and checks for a request that changes data. If an agent tries to finish with unsaved fields, it can return `DIRTY_BUFFER` with the field IDs. The ledger tracks pending writes so a reviewer can see which saves still need confirmation.

Before a save click fires, `probe.py` checks that the target control can receive it. `probe_before_click` scrolls the element into view to find its center, then inspects `document.elementsFromPoint(cx, cy)`. If a modal backdrop or toast covers the target, or `aria-disabled` is set, the kernel stops the click with `occluded_by_overlay`. Otherwise it hovers for `80 ms` and calls `focus({ preventScroll: true })` to confirm the live element responds before clicking.

`aci.py` handles score drift across visual themes and layout changes. `SessionStartNormalizer` converts early read-only step scores into z-scores, and `OnlineACICalibrator` (Gibbs-Candes adaptive conformal inference) adjusts the alert quantile `alpha_t` toward a `0.02` error target whenever read-back shows whether a flagged write failed.

`oracles.py` checks what landed over a path separate from the submit button. For SQLite apps, `read_sqlite_ro` opens the database read-only (`mode=ro`) and checks the expected fields. For exported PDFs, a standard-library parser decompresses content streams and strips invisible text render modes (`3 Tr` and `7 Tr`) so hidden text can't spoof a check. For web portals, `verify_cross_tab_dom` reads fresh page reloads and open browser tabs for saved definition lists and table rows.

In [two HealthAdminBench experiments](/posts/healthadminbench-multi-tab-verification/#results), we tested 12 tasks with two models. The active-tab check triggered unnecessary reviews in 5/24 runs. The separate second-tab test recorded 1/24. With the second tab, full completion was 12/24 and autonomous completion was 11/24. The agent made silent errors in 10/24 runs.

## Try the standalone kernel

Use a fresh directory for the test keys. Don't reuse production keys. The standalone kernel needs a pack and dossier for your test portal. Replace the example URL and selector with yours.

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

For Flow 4.2.0, use a [JSON task file](https://github.com/OpenAdaptAI/OpenAdapt/blob/openadapt-flow-v4.2.0/packages/flow/docs/WRAP.md). Set up a test account and define the inputs, expected change, record check and test values (`canary_params`) in `task.json`. This example assumes a `note` input and a Chrome DevTools WebSocket address in `CDP_URL`. If you're using a local browser, omit `--cdp-url "$CDP_URL"`.

```bash
python -m pip install openadapt==1.28.0 openadapt-flow==4.2.0
python -m playwright install chromium
openadapt wrap --task task.json --param note="Synthetic follow-up" \
  --person "Your Name" --cdp-url "$CDP_URL" -- python my_agent.py
```

Your script reads `OPENADAPT_TASK` and drives the browser through `OPENADAPT_MCP_URL` with `OPENADAPT_MCP_TOKEN` as its bearer token. OpenAdapt can't check actions your script takes outside those tools. Stay at the terminal to review the steps and attend the test run, which can save a record. The [newer wrapper on main](https://github.com/OpenAdaptAI/OpenAdapt/pull/2988) adds `--url`, YAML tasks and pinning. Check `openadapt wrap --help` before using those options.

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
