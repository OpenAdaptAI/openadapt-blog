---
title: "Why a recorded click restored the wrong file 50 times"
date: 2026-12-19
lastmod: 2026-12-19
draft: false
author: "Richard Abrich"
tags: ["computer-use", "agents", "reinforcement-learning", "validation", "testing"]
description: "We swapped two rows in the Trash. Run the Open Skill Commons file recovery task and see why the checker reads both folders."
thesis: "A file recovery task needs to check what stayed in the Trash as well as what reached the Desktop."
audience: "developer"
post_type: "essay"
---

We replayed a click at `(100, 128)` 100 times. It restored the wrong file 50 times. After each run we put both files back in the Trash and reversed their order.

You can [repeat the experiment in your browser](https://openadapt.ai/common#why). Click **Replay recorded click** to recover `poster.txt`, then **Swap rows** and replay it again. The click still lands on the second row, which now contains `notes.txt`.

We built the [Open Skill Commons](https://openadapt.ai/common) so people can share desktop tasks for training open models. File recovery is the first task you can run locally. The [Python kit](https://openadapt.ai/common#developers) includes a sample recording and the code to reset the folders and grade each attempt. You don't need a model to try it.

## Why the checker reads both folders

The [original OSWorld exercise](https://github.com/xlang-ai/OSWorld/blob/main/evaluation_examples/examples/os/5ea617a3-0e86-4ba6-aab2-dac9aa2e8d57.json) asks an agent to recover a deleted party poster on Ubuntu. Its evaluator checks whether a file with the expected name exists on the Desktop. Restoring everything in the Trash would pass that test.

We wanted to catch that mistake. Our version uses two text files in temporary directories, so you can read the whole expected result in `tasks/restore-poster/env.yaml`.

```yaml
goal:
  Desktop: {poster.txt: "Party at 8"}
  Trash: {notes.txt: "Setup at 6"}
```

After the move, `fixture.py` reopens both folders and reads every file. If the notes have moved too, the comparison in `verify.py` returns zero even though the poster is in the right place.

If the checker can't read the Desktop, it returns no score. Comparing a missing value with the expected file would count a read error against the model.

## Try the same row twice

[Download the kit](https://openadapt.ai/downloads/openadapt-cu-kit.zip) and unzip it. Review the task code first because it'll run with your permissions. You'll need `uv` and an active Python environment running 3.11 or later. Start in the directory that contains `openadapt-cu-kit/`.

```sh
uv pip install -e ./openadapt-cu-kit
cd openadapt-cu-kit
openadapt-cu validate ./bundle
```

The sample recording stores a mouse press and a release in `events.parquet`. One row in `steps.parquet` groups them into a click. The coordinates tell you where the click landed. They don't tell you which file will be there next time.

Run this in Python from inside `openadapt-cu-kit/`. Each call to `reset` recreates the files. The seed sets their order.

```python
from openadapt_cu import load_env

with load_env("./tasks/restore-poster") as env:
    for seed in (0, 1):
        files, _ = env.reset(seed=seed)
        name = files["Trash"][1]
        _, reward, _, _, info = env.step(name)
        print(seed, name, reward, info["outcome"])
```

```text
0 poster.txt 1.0 verified
1 notes.txt 0.0 wrong_effect
```

Change `name = files["Trash"][1]` to `name = "poster.txt"` and both attempts pass. That's how the kit's built-in rule works. It picked the right file on all 100 runs when we ran `openadapt-cu eval ./tasks/restore-poster --episodes 100`.

In a separate experiment, we gave a program the filenames as text and let it pick either row or finish without moving anything. After 100 training episodes, it had learned a two-entry lookup table. It picked the poster in both orders. Those were the only two inputs we tested.

## What else has to stay put?

In [OSWorld issue 193](https://github.com/xlang-ai/OSWorld/issues/193), a contributor questioned a GIMP task that mentioned resizing a layer while the evaluator checked the height of the export. Resizing a layer can leave the canvas untouched. An agent could follow the instruction and still get a zero.

If the goal is a PNG that's 512 pixels high, ask the agent to scale the entire image and preserve its proportions. Test the checker with two exports. In one, scale the whole image. In the other, shrink just the layer inside the original, taller canvas. Only the first should pass.

[SpreadsheetBench task 408-5](https://eval.raycaster.ai/benchmarks/spreadsheetbench/tasks/spreadsheetbench-408-5/) asks for an Excel macro and allows a direct edit. Here's a variation for Calc. Combine BR1 sales into one row without macros and leave other branches' records intact.

Put a BR2 sale between two BR1 entries. If a solution sums the right cells and then deletes the entire range, the BR1 total will still be correct. The checker also needs to find the BR2 sale, just as it needs to find `notes.txt` in the Trash.

## How to share a failing example

To demonstrate the problem without sharing a customer's report, enter invented amounts in a blank workbook. Add rows until the error recurs. Before you start the [local recorder](https://github.com/OpenAdaptAI/OpenAdapt/tree/main/packages/capture), check the recent-files menu. A customer's name can turn up there even when every number in the sheet is invented.

Covering the name in a video can leave it in a window title or the accessibility data. Open each file you intend to share and leave out anything you can't inspect. The kit's sample recording uses [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.en). Check that you have permission to share your own files under the license you choose.

A useful [task report on GitHub](https://github.com/OpenAdaptAI/OpenAdapt/issues) includes the starting workbook and the expected result. Someone who hasn't seen your solution should be able to tell which BR1 total is correct and which BR2 sale must survive.

## When two out of five attempts pass

The [workbench](https://openadapt.ai/common#workbench) uses six scripted examples to demonstrate how we'd review attempts for training. Take the scores `[1, 0, 0, 1, 0]`. Did the model pick the wrong row, or did a window open late and change the starting conditions? If the window opened late, fix the reset and rerun that attempt.

[Group relative policy optimization](https://huggingface.co/docs/trl/grpo_trainer), or GRPO, compares the reward for each attempt with the others in its group. Five equal rewards give it no ranking. Even with a 20% chance of success on each independent try, a model will miss all five about a third of the time. Before setting that task aside, try it with exactly the controls the model had. A missing keyboard shortcut could explain all five failures.

## What counts as an unfamiliar task?

Our lookup table has already seen both ways to arrange the Trash. A hundred more runs on the same two layouts won't tell us whether the program can recover a different file.

To measure what a model learns from Commons data, we'd train two copies of the same base model with equal compute. In one run, Commons tasks would replace a fixed share of the usual training data. If we're testing on a workbook, every translation and rearrangement of that workbook has to stay out of both training sets.

The action budget matters too. On OSWorld-Verified, the [OpenCUA team](https://huggingface.co/xlangai/OpenCUA-72B#online-agent-evaluation) reported 39.0% success for OpenCUA-72B and 31.2% for Claude 4 Sonnet at 15 steps. At 50 steps the scores were 44.9% and 43.9%. The gap shrank from 7.8 percentage points to one.

## The cost of an independent rerun

We estimate that 10,000 monthly submissions would cost about $64,000 for human review and $1,200 for compute. That's assuming half become usable tasks, all short Linux exercises built from existing templates.

We allowed eight minutes per accepted task for an independent rerun, including time lost on unsuccessful reproductions. At $45 an hour, doubling that allowance to 16 minutes adds $30,000 a month. The [labor savings calculator](https://openadapt.ai/calculator) lets you vary review time and hourly cost for your own workload.

Our [funding plan](https://openadapt.ai/common#funding) calls for setting aside 10% of recurring service revenue for public work alongside grants. Community tasks would be available to everyone at the same time. Enterprise workflows and customer data stay private.

For the poster, a reviewer can check the result by opening two files. On the Desktop, `poster.txt` should still say “Party at 8”. In the Trash, `notes.txt` should still say “Setup at 6”.
