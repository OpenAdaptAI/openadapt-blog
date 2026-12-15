---
title: "Run a local test of the saved record check"
date: 2026-08-29
lastmod: 2026-12-15
draft: false
author: "Richard Abrich"
tags: ["openadapt-flow", "quickstart", "safety", "validation", "automation"]
description: "Use the OpenAdapt quickstart to compare two runs on sample patient data. See where the second run stops and how to read its receipt."
thesis: "The local quickstart shows how to check a saved note and inspect the receipt when OpenAdapt stops."
audience: "developer"
post_type: "essay"
---

MockMed closes the form and shows “Encounter saved.” When you reopen the record, you can see the encounter, but the note is missing. The local quickstart shows how OpenAdapt catches that difference and when it asks you to check the record.

## Run it

[Install uv](https://docs.astral.sh/uv/getting-started/installation/), open a terminal in a writable folder and run this command.

```bash
uvx --python 3.12 openadapt@latest quickstart
```

If you don't have Python 3.12 or Chromium, the first run downloads them. The demo uses sample clinic records and makes no model calls. You don't need an account or API key. Add `--watch` if you want to see the browser.

## What the screen said and what the record held

A script shows OpenAdapt how to add a triage note. OpenAdapt repeats the task with new text. The standard quickstart includes both a verified save and a stopped run.

| What to check | Verified save | Stopped run |
|---|---|---|
| After the click | The form closes without an error | The form closes without an error |
| After reopening | The note matches what OpenAdapt typed | The expected note is missing |
| Terminal result | `VERIFIED` | `STOPPED` |

If the result is `RECONCILIATION_REQUIRED`, don't retry until you've checked the record. Submitting again could create a duplicate encounter.

You'll also see the demo interrupt a batch after the first note. When the runner restarts, it checks its log, skips the note it already saved and finishes the second.

## Inspect the receipt

Follow the terminal link to `openadapt-quickstart/run-1/seal.html`. Check the outcome and compare the intended values with the values OpenAdapt read after reopening. Keep the folder private because the page includes the report. If you run the demo again, use the new folder name printed in the terminal.

To check the signature offline from the terminal, run this command from the same directory as the quickstart.

```bash
uvx --python 3.12 openadapt@latest verify openadapt-quickstart/run-1
```

## How often did a separate check catch a bad save?

In a separate experiment, we tested a server that rejected a write after the screen showed success. The fault test behind the numbers below ran that fault and 8 others, plus 1 clean control, through OpenAdapt's replay engine against a test record service, 9 runs per scenario. It judged the result by reading the service's database file directly. In that test, 72 of 90 runs left the record wrong.

| Check after the save | Bad saves it passed | Share of the 90 runs |
|---|---|---|
| Trusted the success banner | 54 of 72 bad saves (75.0%) | 60.0% |
| One separate read of the record | 9 of 72 bad saves (12.5%) | 10.0% |
| Read every table in the test database | 0 of 72 bad saves | 0.0% |

The 9 bad saves that one separate read passed were all the same fault, an extra write to a billing table that the read didn't cover. The zero in the last row holds only inside that test database. The study calls its results a coverage check over a short, hand-written fault list, so its rates aren't estimates of how often real systems fail.

In the timeout scenario, the save landed but the reply didn't reach the client, so the program stopped anyway. That's 9 of 18 runs that had saved correctly.

The method and its limits are in [the fault study write-up](/posts/silent-wrong-action/) and in [EFFECT_E2E.md](https://github.com/OpenAdaptAI/openadapt-flow/blob/aee094193b232f472f991be6fa9b33c3c4b3f9be/benchmark/effect_e2e/EFFECT_E2E.md).

## How OpenAdapt checks what landed in your app

In the quickstart, OpenAdapt checks that the form closed without an error and compares the reopened note with the text it typed. Some portals use multi-step forms where a reload would lose work. A separate read-only tab can preserve the working screen. On Stanford HealthAdminBench, that second-tab check cut false stops from 20.8% to 4.2% ([multi-tab verification study](/posts/healthadminbench-multi-tab-verification/)).

If a supported API can make the whole change, [use the API](/posts/openadapt-vs-api/). A read-only API, a database view or an exported file can also provide an independent check.

## Try the same test on your own tool

You can run this check without OpenAdapt:

1. Pick one save. Write down the record ID and the field values you expect.
2. After the click, read those values back from the server instead of trusting the confirmation message: query a read-only API or database view if you have one, or reopen the record or check a separate read-only tab when the app supports it.
3. Pass the run only if the record exists once, with those values, and nothing else changed.
4. Break the save on purpose by having the server reject it after the screen shows success.

If your tool still reports success after step 4, its check shares state with the optimistic screen.
