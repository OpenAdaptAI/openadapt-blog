# Near-miss candidates from no-post scans

Written by scripts/scan_and_classify.py on days the classifier found no
post. Mine it for future posts; see docs/AUTOMATION.md.

## Scan 2026-10-16

- **Gate every saving run by default (openadapt-flow #497, #500, #486 approval UI, #184 Desktop approval)** — A strong, defensible design stance: autonomous agents should not be allowed to save by default; a human must approve each write unless explicitly opted out. This is a transferable principle for anyone building agentic automation around consequential actions.
  - Missing: No data yet on real-world impact (how often does a person actually catch a bad save? how much does this slow things down?). Needs a worked example or measured outcome, not just the policy description, to be more than an assertion.
  - Source: https://github.com/OpenAdaptAI/openadapt-flow/pull/497, https://github.com/OpenAdaptAI/openadapt-flow/pull/500, https://github.com/OpenAdaptAI/openadapt-flow/pull/486, https://github.com/OpenAdaptAI/openadapt-desktop/pull/184
- **Real legacy UIs break label-based heuristics for finding 'the save' (confirmation dialogs, icon-only buttons, unlabeled floating controls)** — A recurring, general lesson for UI-automation builders: never infer risk/consequence from a button's label or accessible name alone, because real enterprise software (OpenEMR, openIMIS) routinely has saves with no name, saves hidden behind confirm dialogs, and saves with no table-row identity at all. The fix pattern -- structural/positional binding instead of label matching -- is a genuinely non-obvious engineering lesson.
  - Missing: Needs one concrete, demoable worked example (screenshots or a short before/after clip showing the compiler misclassifying then correctly classifying a real app's save) rather than three separate PR descriptions; also needs to clearly be new ground versus prior OpenEMR-focused posts.
  - Source: https://github.com/OpenAdaptAI/openadapt-flow/pull/487, https://github.com/OpenAdaptAI/openadapt-flow/pull/496, https://github.com/OpenAdaptAI/openadapt-flow/pull/499, https://github.com/OpenAdaptAI/openadapt-flow/pull/498
- **29% faster OpenEMR replay via settle reuse and OCR memoization** — A concrete before/after number (40.9s -> 29.4s) on a real workflow replay without weakening checks.
  - Missing: No broader lesson beyond 'we cached things and avoided redundant waits'; reads as a changelog entry unless paired with a wider principle about verification-speed tradeoffs.
  - Source: https://github.com/OpenAdaptAI/openadapt-flow/pull/501
- **Cloud Seal: cryptographically signed receipts attached to verified run reports** — An end-to-end trust chain (Cloud signs, agent verifies against pinned keys, fail-closed throughout) is a 'how a hard thing works' candidate for supply-chain-style trust in agent automation.
  - Missing: No narrative yet of why this matters to an outside reader (a real incident it would have caught, or a demo of tamper detection); currently just an architecture description.
  - Source: https://github.com/OpenAdaptAI/openadapt-flow/pull/506, https://github.com/OpenAdaptAI/openadapt-agent/pull/70, https://github.com/OpenAdaptAI/openadapt-agent/pull/68

## Scan 2026-11-27

- **openIMIS full 200-claim benchmark split (148 autonomous/verified, 50 escalated to human, 2 stopped, 0 saved wrong)** — A concrete, checkable number showing an agent pipeline that achieves zero silently-wrong saves across 200 claims by escalating ~25% of cases to a human rather than guessing -- a strong data point about designing automation that fails safe instead of fails silent.
  - Missing: Needs the benchmark's own methodology write-up (what openIMIS is, what a 'paused for human review' case looks like, why 2 stopped) rather than a bare doc-refresh summary, plus framing distinct from the already-published silent-wrong-action study so it reads as a new result, not a bigger N on the same thesis.
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2718
- **Verdict tiers and entity-scoped frames to stop false-stops from unrelated row movement** — Names a real, general trap in write-verification design: a whole-database 'did anything else change' check stops correct writes whenever unrelated rows move for benign reasons (scheduler rows, recomputed totals, per-watcher notifications), which is a non-obvious lesson for anyone building strict read-back verifiers.
  - Missing: No measured false-stop rate before/after (how many of how many runs were wrongly blocked), and no worked example walkthrough -- needs the evidence artifact (openadapt-internal evidence/false-stops-2026-11) turned into citable numbers.
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2425

## Scan 2026-11-28

- **Arm A vs Arm B OCR constellation grounder benchmark (#2749)** — A scale-normalized, local, no-egress grounding method resolving duplicate/blank UI fields via OCR constellations is a legitimately hard, general problem with a clean reader takeaway if the benchmark numbers show a surprising gap.
  - Missing: needs the actual Arm A vs Arm B benchmark results (pass rates, cost/latency) on the EMR fixture and vision_hardening suite
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2749
- **General four-level on-screen verification ladder (same_screen checks) (#2730, openadapt-ops #392)** — Extends the silent-wrong-action thesis to UIs with no separate post-save screen (grids, toggles, auto-save), which is a real-world gap practitioners hit constantly.
  - Missing: needs new data showing how often same_screen checks catch or miss errors versus the previously published separate-read numbers; otherwise it's a restatement of the earlier post's thesis
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2730, https://github.com/OpenAdaptAI/openadapt-ops/pull/392
- **openadapt.wrap 2-line SDK + SimplexTransducer safety stack (#2732, #2735, #2737, #2739, #2744, #2748)** — A general pattern of wrapping any agent/function with commit-boundary protections (WAL, CoW rollback, egress gates) is a broadly applicable idea about safe automation of flaky agents.
  - Missing: needs a concrete failure story or benchmark showing the wrap catching a specific class of silent failure in practice, with before/after numbers, not just a feature list
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2732, https://github.com/OpenAdaptAI/OpenAdapt/pull/2735, https://github.com/OpenAdaptAI/OpenAdapt/pull/2737, https://github.com/OpenAdaptAI/OpenAdapt/pull/2739, https://github.com/OpenAdaptAI/OpenAdapt/pull/2744, https://github.com/OpenAdaptAI/OpenAdapt/pull/2748

## Scan 2026-11-29

- **PR #2758: exact closed-loop read-back fix (SequenceMatcher 0.92 threshold let dropped letters like 'Lovelace'→'Lovelce' pass)** — It's a concrete instance of a verifier trusting a fuzzy match and silently accepting wrong data, which is the same class of problem as the published silent-wrong-action study
  - Missing: This re-applies an already-published thesis to one more component; would need a broader, novel angle (e.g. a survey of how many places in the codebase had similar fuzzy-match fail-opens) or new data to stand alone
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2758
- **PR #2757/#2755: ConstellationGrounder + Set-of-Mark bakeoff reaching 0 wrong clicks across benchmarks** — A '0 wrong clicks' claim across multiple arms is the kind of surprising-result-with-data that could anchor a post about how grounding actually gets made reliable
  - Missing: Needs the actual bakeoff numbers/table (run counts, cost, arm-by-arm comparison) pulled out and presented; currently only described qualitatively in PR text
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2757, https://github.com/OpenAdaptAI/OpenAdapt/pull/2755, https://github.com/OpenAdaptAI/OpenAdapt/pull/2751
- **PR #2753/#2765: 'living program' coincidence pruning preventing wrong-row/wrong-patient clicks across repeated runs** — Describes a general trap (icon-only row actions losing identity when adjacent constant columns look like labels) that could illuminate a broader lesson about automation generalizing across runs
  - Missing: Needs a concrete before/after example or screenshot showing the wrong-patient click prevented, plus data on how often this would have misfired in practice
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2753, https://github.com/OpenAdaptAI/OpenAdapt/pull/2765, https://github.com/OpenAdaptAI/OpenAdapt/pull/2761

## Scan 2026-12-01

- **Step-cap false VERIFIED fixes (#2797, #2836) and strict evidence matcher (#2784)** — Continues the silent-wrong-action story: 38/38 and then 7/7 additional step-capped episodes were getting VERIFIED despite no real save, and toast/sentence read-backs were silently passing fake confirmations -- concrete new fault classes with real counts.
  - Missing: A fresh angle beyond the already-published thesis: ideally a roundup after the fault classes stabilize, with a total count of silent-wrong-action modes closed and whether any new category of miss remains, mirroring the structure of the original study but with a genuinely new number or named residual miss.
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2797, https://github.com/OpenAdaptAI/OpenAdapt/pull/2836, https://github.com/OpenAdaptAI/OpenAdapt/pull/2784
- **Quickstart Act 3: crash and restart of a batch using an idempotency ledger** — A concrete, demoable story about at-most-once delivery across a process crash -- the kind of 'how a hard thing actually works' piece readers like, especially non-technical ones watching a tutorial recover from SIGKILL.
  - Missing: Needs a screenshot/terminal transcript of the actual quickstart run and ideally a count of how often this scenario surfaces in real usage, to make it more than 'we built a demo'.
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2840
- **Windows UIA strict census caused a 25x read amplification and a crash** — A good debugging story: one safety guard (#2291) turned a single value read into ~25 provider calls, causing timeouts and an access-violation crash -- a general lesson about guard re-entrancy costs.
  - Missing: Needs to be generalized beyond 'we fixed our own regression' into a broader lesson for practitioners building similar guards/wrappers, plus before/after latency numbers.
  - Source: https://github.com/OpenAdaptAI/OpenAdapt/pull/2787, https://github.com/OpenAdaptAI/OpenAdapt/pull/2788, https://github.com/OpenAdaptAI/OpenAdapt/pull/2795
