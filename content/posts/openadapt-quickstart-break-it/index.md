---
title: "The app says it saved the note. Where did it go?"
date: 2026-08-29
lastmod: 2026-12-16
draft: false
author: "Richard Abrich"
tags: ["openadapt-flow", "quickstart", "safety", "validation", "automation"]
description: "Use the OpenAdapt quickstart to compare two runs on sample patient data. See where the second run stops and how to read its receipt."
thesis: "The local quickstart shows how to check a saved note and inspect the receipt when OpenAdapt stops."
audience: "developer"
post_type: "note"
---

Expect one `STOPPED` result in this demo. MockMed closes the form and shows “Encounter saved.” When you reopen the record, you can see the encounter, but the note is missing. The local quickstart shows how OpenAdapt catches that difference and when it asks you to check the record.

## Run it

[Install uv](https://docs.astral.sh/uv/getting-started/installation/), open a terminal in a writable folder and run this command.

```bash
uvx --python 3.12 openadapt@latest quickstart
```

If you don't have Python 3.12 or Chromium, the first run downloads them. The demo uses sample clinic records and makes no model calls. You don't need an account or API key. Add `--watch` if you want to see the browser.

## What the screen said and what the record held

A script shows OpenAdapt how to add a triage note. OpenAdapt repeats the task with new text. The standard quickstart includes both a verified save and a stopped run. Including the restart test, the final summary should show 4 saves, 3 verified, 1 stopped and 0 model calls.

| What to check | Verified save | Stopped run |
|---|---|---|
| After the click | The form closes without an error | The form closes without an error |
| After reopening | The note matches what OpenAdapt typed | The expected note is missing |
| Terminal result | `VERIFIED` | `STOPPED` |

If the result is `RECONCILIATION_REQUIRED`, don't retry until you've checked the record. Submitting again could create a duplicate encounter.

You'll also see the demo interrupt a batch after the first of 2 notes. When the runner restarts, it checks its log, skips the note it already saved and finishes the second.

{{< study-figure >}}

## Compare the two run folders

Use the folder name printed in your terminal. If you run the demo again, it creates a new folder. Keep the files private because the offline report includes the recorded values.

- Open `openadapt-quickstart/run-1/seal.html` to inspect the verified note.
- Look in `openadapt-quickstart/run-looks-fine/` for the intentional stop. Compare the expected note with what the app showed after reopening.

Check the signature on the first run and ask the CLI to explain the stop on the second.

```bash
uvx --python 3.12 openadapt@latest verify openadapt-quickstart/run-1
uvx --python 3.12 openadapt@latest flow explain openadapt-quickstart/run-looks-fine
```

A signature can verify a report even when the save failed. Read the outcome before you decide what to do.

## Try the check in a test app

Write down the record ID and the values you expect. Submit the change and reopen the record. Confirm that the values match and that the app created only one record. If the check misses an error, inspect which record and fields it read.

For a test of what happens when a check covers only part of a record, see [our separate fault study](/posts/silent-wrong-action/).
