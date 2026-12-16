---
title: "What broke when we upgraded four web apps?"
date: 2026-11-26
lastmod: 2026-12-15
draft: false
author: "Richard Abrich"
tags: ["benchmark", "browser-automation", "playwright", "agents", "safety", "validation"]
description: "We tested 60 tasks across four upgrades. Mealie accounted for 14 of the 18 stops, and its only initial success failed on replay."
thesis: "A shared REST check let us count matching records but left the benchmark blind to its own mistakes."
audience: "developer"
post_type: "note"
---

We tested 15 tasks per app across four upgrades. The benchmark script found the expected record in 42 of 60 runs and stopped 18. It used the same check to score its own work, so we couldn't measure how often it missed an error. We withdrew the comparison.

**Correction, December 15, 2026.** We incorrectly attributed the repairs to OpenAdapt. The benchmark script imported no OpenAdapt code. It ran its own repair loop, used the same REST query to confirm and score a save, and set the silent-error flag to a constant. Silent errors were not independently measured. See the [upstream correction](https://github.com/OpenAdaptAI/OpenAdapt/blob/570d10d22/benchmarks/public-runs/README.md#L51-L53) and [Appendix E of the revised paper](https://arxiv.org/pdf/2611.39728v3#page=29).

## Why Mealie accounted for most of the stops

We recorded browser actions on the older release of each app and tried them on the newer release. Mealie added controls to its dialogs. Its interface numbers inputs in the order they appear. Adding a checkbox can shift the IDs of the remaining fields, so a script looking up a field by number can find a different control.

| Application and releases | Initial matches | Stops | Repeat matches |
|---|---:|---:|---:|
| Gitea `1.21.11` to `1.23.6` | 15 | 0 | 15 |
| Vikunja `0.23.0` to `0.24.6` | 13 | 2 | 13 |
| Memos `0.18.2` to `0.24.0` | 13 | 2 | 13 |
| Mealie `1.12.0` to `2.8.0` | 1 | 14 | 0 |

The script found the Dinner category in Mealie on the first run. When the script reused the repaired selectors, the check failed. Across the four apps, 41 of 42 initial matches passed again. A failed query alone can't tell us whether the save failed or the query missed it.

## What you can check

In the [pinned run records](https://github.com/OpenAdaptAI/OpenAdapt/blob/2e04dbdde5a6c1cf7c8f5741580ff9a906458354/benchmarks/public-runs/clean_ui_drift_n60_results.json), group the workflows by app. Under `arm4_commitjit`, count `verified` for initial matches, `claimed_success` set to false for stops and `warm_verified` for repeat matches. Ignore the fixed `silent_error` field.

For the [Dinner receipt](https://github.com/OpenAdaptAI/OpenAdapt/blob/2e04dbdde5a6c1cf7c8f5741580ff9a906458354/benchmarks/public-runs/clean_ui_drift_n60_results.json#L3936-L3969), inspect `ed25519_receipt.payload`. The signature covers the container digests and both verification results. It excludes the promoted selectors and the silent-error flag.
