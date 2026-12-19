---
title: "The guardrail that rejected correct saves"
date: 2026-12-17
draft: true
author: "OpenAdapt Team"
tags: ["verification", "agents", "guardrails", "benchmarks"]
description: "OpenAdapt's save verifier was built to catch silent wrong saves, but on a real OpenEMR benchmark it instead rejected correct ones."
thesis: "A verifier calibrated on narrow assumptions about what counts as a correct save will reject real correct work, and only a messy real benchmark reveals those false holds."
audience: practitioner
post_type: essay
---

OpenAdapt's `openadapt.wrap` verifier exists to catch an agent's silent wrong saves: a banner that says "Saved" when the backend dropped the data. On a real prior-authorization benchmark built on OpenEMR 8.0.0.3 (synthetic patients), the same verifier spent several merged fixes doing the opposite: halting, holding, or scoring as unverified work that was already correct. If you build verification for agents, the failure mode worth watching isn't only "the checker missed something." It's "the checker was wrong about what correct looks like, and it said no to work that was fine."

## A blank value isn't always a mistake

`openadapt.wrap` checked every `fill_form` plan before any field was written, and it treated a blank value in the plan as always wrong, because a blank can clear a field. Agents clear a search box before typing a new query all the time. On the OpenEMR benchmark, that assumption halted [4 of the first 6 wrapped dev episodes](https://github.com/OpenAdaptAI/OpenAdapt/pull/2853) before a single field was saved, and 2 of 3 pilot episodes the same way. The unwrapped agent finished the identical tasks. The fix narrowed the rule: a blank value is only a problem in a plan that also submits, where an empty field would actually get saved. A plan with no submit writes nothing durable, so it needed no gate at all.

## One screen was never the whole record

The verifier's model of a confirmed save was a single screen: every value the agent typed, visible as plain text, under a label its vocabulary recognized. Real EMRs don't work that way. Records spread across several screens. Summary views cut long values short. The full value shows only when you reopen the record, which the verifier had been treating as an unsaved draft. On the same OpenEMR benchmark, this meant [every correct save the wrapped agent made ended up unverified: 6 of 6 dev episodes a screen-only judge scored correct](https://github.com/OpenAdaptAI/OpenAdapt/pull/2867). `HOLD_DONE` kept sending the agent back to look for values it had already saved, until the run ran out of steps. The fix had the verifier pin the record's identity at commit time and confirm a value if it reappeared verbatim anywhere tied to that record, including a reopened, untouched form.

Fixing that view still left a gap in how the verifier talked to the agent about what it hadn't confirmed. When a value was saved but shown shortened or on a different screen, the hold hint told the agent the value was "not visible" and to enter it, save, and recheck. On a web EMR that cuts values short in its summary, agents with the correct form already open cancelled it and kept searching instead of reopening the record, [losing one held-out episode and one dev episode, both with correct records](https://github.com/OpenAdaptAI/OpenAdapt/pull/2872). The fix made the hint name exactly what was confirmed, what wasn't, where it looked, and stopped it from ever suggesting the agent cancel or redo a correct form.

## A control blacklisted mid-loop cost real tasks

A separate guard watches for an agent making no progress and tells it which controls not to retry. On a two-state cycle (a chart and a new-encounter form, which both arms of the OpenEMR benchmark use), the guard blacklisted the control the agent needed next, because it attributed "nothing changed" to the wrong step in the cycle. On a fresh held-out run, wrap listed "New Encounter" under "Do not retry," and the agent gave up. That was [the entire gap between the wrapped and unwrapped arms on that run: 35 of 40 tasks versus 37 of 40, with 0 silent wrong saves in either arm](https://github.com/OpenAdaptAI/OpenAdapt/pull/2880). The checker wasn't catching a real risk here; it was penalizing a legitimate retry loop it had never been tested against.

## Over-collecting what must match produced the same failure

A verifier that requires too much evidence fails the same way as one with too narrow a view. `wrap` compiled a "must match" obligation for every date, amount, ID, and quoted phrase it found anywhere in the run, including documents that only passed through, like a pasted referral letter. A fact that document carried but the task never saved became required anyway, holding correct runs at DONE and releasing them unverified because the saved record never showed values nobody asked it to save in the first place. The fix [restricted required values to what the instruction actually asked to write](https://github.com/OpenAdaptAI/OpenAdapt/pull/2877).

The same over-narrow matching showed up in how the verifier read labels. A quoted phrase only verified under a label made entirely of recognized free-text words, like "note" or "comment." A correct save shown as "Customer Details: `<phrase>`" or "Clinical Notes: `<phrase>`" was rejected, because "customer" and "clinical" weren't on that list, even though the phrase itself matched exactly. The [fix extended the label rule to compound labels whose head noun is a free-text word](https://github.com/OpenAdaptAI/OpenAdapt/pull/2851), as long as nothing before it points at another record or an unsaved draft.

## The fixes came from running the same real benchmark again

None of these were discovered by writing a new unit test for a hypothetical edge case. Each came from running the wrapped agent against the same OpenEMR prior-authorization benchmark repeatedly, then tracing exactly which assumption in the verifier's model of "what a correct save looks like" was wrong: one screen instead of a pinned record across screens, a fixed label vocabulary instead of compound labels, attribution of "no progress" to the wrong step in a cycle, obligations collected from anything the agent saw instead of only what the task asked it to write.

It's worth saying plainly that this window's fixes didn't all go one direction. The same verifier also had a case where it was too loose: on a 135-episode HealthAdminBench run, 38 episodes hit the step cap without a DONE signal and were settled as VERIFIED anyway, and none of those 38 passed the official grader. [That path was closed off separately](https://github.com/OpenAdaptAI/OpenAdapt/pull/2900), by requiring an actual Rung 2 or Rung 3 pass at the step cap instead of a shortcut. Over-strict and over-loose are the same underlying problem: the verifier's model of "correct" didn't match the real system, in opposite directions.

If you're building a verifier, guardrail, or approval gate for an agent, the number worth tracking isn't only how many bad actions it caught. It's how many good ones it rejected, and you won't find that number by running the cases you designed the checker around. You find it by running it, repeatedly, against the messy real application it's supposed to protect.
