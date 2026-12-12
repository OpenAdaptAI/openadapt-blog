---
title: A verifier too strict to see correct work
date: 2026-12-02
draft: true
author: "OpenAdapt Team"
tags: [verification, agents, emr, evaluation, reliability]
description: A benchmark on a real EMR found a save-verification check rejected 6 of 6 correct saves, and three fixes show why strict isn't the same as right.
thesis: A verification check that never trusts unconfirmed evidence can reject correct work just as badly as one that trusts too easily, when it assumes one screen, one label, uneditable text.
audience: practitioner
post_type: essay
---

On a prior-authorization benchmark against a real EMR (OpenEMR 8.0.0.3, with synthetic patients), a wrapped agent made 6 correct saves in 6 dev episodes. Every one of them came back unverified. The agent hadn't done anything wrong. The check had.

This is the failure mode nobody designs for on purpose. You build a verifier that refuses to trust a success banner, because a banner can lie. Then you point it at real software, and real software doesn't hand you clean, single-screen evidence. It spreads a record across tabs. It truncates a summary to fit a table cell. It shows the full value only if you reopen the form. A check that was built to never be fooled ends up unable to see what's right in front of it.

## What the check assumed

`openadapt.wrap`, OpenAdapt's save verifier, checks a save the way a careful person checks their own work: it reopens the record and reads back what's actually there. Before [PR #2867](https://github.com/OpenAdaptAI/OpenAdapt/pull/2867), that check had three built-in assumptions, and each one broke on contact with a real EMR:

| Assumption the check made | What broke it |
|---|---|
| Every value shows on one screen | The prior-authorization record was split across views. No single screen carried every value the agent had saved. |
| Saved values appear as non-editable text | The full value showed up only when the agent reopened the record in its own form. The check treated that reopened form as an editable draft, so it recorded no evidence of a save. |
| Labels match a known vocabulary | Labels like `From:`, `To:`, and `DOB:` never matched the date vocabulary the check already knew, so a correctly dated field still read as unconfirmed. |

The result, per [PR #2867](https://github.com/OpenAdaptAI/OpenAdapt/pull/2867): "every correct save the wrapped agent made ended unverified: 6 of 6 dev episodes that a screen-only judge scored correct." The hold gate (`HOLD_DONE`) kept sending the agent back to look for evidence that didn't exist in the form the check expected, until the run hit its step cap.

## Three fixes, three distinct causes

The team didn't loosen the check. Across three merged PRs, they changed what counts as confirmed evidence, each closing a distinct way the careful-looking check produced a false negative.

1. [PR #2867](https://github.com/OpenAdaptAI/OpenAdapt/pull/2867) bound confirmation to the pinned field. Wrap now remembers which field each typed or selected value went into, before the commit. After the commit, a write counts as confirmed when a screen's saved text shows every pinned value, either verbatim (6 characters or more) or in a form the read-back provider marks `reopened`: loaded again after the save, untouched. This same field-bound record is what [PR #2871](https://github.com/OpenAdaptAI/OpenAdapt/pull/2871) reuses after a crash: a resumed session replays the saved writes from the write-ahead log, so it doesn't redo or duplicate work that already saved.

2. [PR #2872](https://github.com/OpenAdaptAI/OpenAdapt/pull/2872) fixed the hint the agent saw while the judge was still looking. Binding confirmation to the pinned field fixed the judge, but when the hold gate held a correct save, its hint said the values were "not visible in the saved result" and told the agent to enter them, save, and recheck the saved view. On a web EMR whose record summary cuts values short, an agent that already had the right form open read that as a signal to cancel and redo the work. PR #2872 reports this lost 1 held-out episode and 1 dev episode, both with correct records. The fix makes the hint name exactly which values are already confirmed, which are unseen and why, what screen the check looked at, and whether that screen even showed the record. It also tells the agent to reopen the saved record to read a hidden or shortened value, and it never suggests cancelling or redoing a correct form.

3. [PR #2853](https://github.com/OpenAdaptAI/OpenAdapt/pull/2853) let a blank value mean "clear" instead of "invalid." Wrap's form-plan check had refused any blank value, because a blank value can mean clearing a field. But agents routinely blank a search box before typing a new query, with no submit in the same plan. On the same prior-authorization benchmark, this halted 4 of the first 6 wrapped dev episodes, and 2 of 3 pilot episodes, before the agent had saved anything. The unwrapped agent finished the same tasks. The fix refuses a blank value only in a plan that also submits, since that's the only case where it would save an empty field durably. A plan with no submit writes nothing durable, and the save click that follows gets its own, separate check.

## Strict isn't the same as right

Put the three together and a pattern shows up. None of these checks were wrong to be suspicious. They were wrong about what "unconfirmed" could mean in a real application: a value can be unconfirmed because it's missing, or because the check looked at the wrong screen, read a truncated summary, or misread a blank-and-retype as a destructive edit. [PR #2849](https://github.com/OpenAdaptAI/OpenAdapt/pull/2849) names this distinction directly in OpenAdapt's receipt vocabulary. A save earns VERIFIED with a basis: `post_save_screen` at level 1, `reopened_record` at level 2. An incomplete check, where a field was never read or a flag was never observed, earns the weaker word RECORDED. That word names what the check actually saw.

That's the real fix, and it isn't a looser check. It's a check that can tell the difference between "I didn't find this" and "this isn't true." A verifier that collapses those two into one answer will reject real work every time the system under test doesn't hand it evidence the way the check expected: one screen, one label, uneditable text.

If you're building or evaluating a verification layer for agents acting on real software, the benchmark should report two rates: how many wrong actions the check catches, and how many correct actions it rejects. The second rate, and the reason behind it, shows whether a check is strict or simply wrong.
