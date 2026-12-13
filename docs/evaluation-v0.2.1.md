# Evaluation protocol v0.2.1 (audit rounds)

Status: **preregistered**. This page, the added fixtures, the oracles at this commit and the decision rules were committed before any run of the rounds below. Results are added under "Results" in later changes; nothing above that heading is edited afterwards, and the oracles are not changed after any round has produced data (a later defect is reported, not fixed in place).

## Why

An acceptance audit of the first v0.2.0 evaluation ([evaluation-v0.2.md](evaluation-v0.2.md), round r1) raised four points, all accepted:

1. The skill was never invoked in the 24 task runs of the skill and composition arms, and loaded for 1 of 2 matching prompts in the install check. Whether that is "not discovered", "discovered but not chosen", or correct non-activation was not recorded.
2. Two oracle defects affected 16 runs. The original results stay as they are; the affected cases are rerun in a separate round and the final files are kept so anyone can rescore.
3. The valid tasks were at ceiling. A harder suite aimed at the original AWP objectives is needed.
4. Resource and attention use should be measured, and the snippet's longer reports explained.

The tag `v0.2.0` exists in the public repository and is not moved, deleted or recreated; no release was published from it. Everything here ships as v0.2.1.

## Three different questions

- **Automatic activation:** does the agent load the skill on its own for a matching task?
- **Explicit activation:** if the user names the skill, does it load?
- **Behavioral effect:** when the guidance is in context, does the agent do better work?

Rounds A, r2 and r3 below keep these apart. A skill can be installable and safe with unreliable automatic activation and no measured effect.

## Budget

One cumulative ledger (the existing v0.2.0 ledger, USD 10.00 cap). Spent before these rounds: USD 1.94 (task runs 1.85, install check 0.09). The earlier limit of USD 6.00 for task evaluation is cumulative and unchanged, so the rounds below may add at most USD 4.15 of task runs; they are capped lower. The activation probe is separate from the task limit.

| Round | Purpose | Cap |
|---|---|---|
| A | activation probe, description variants | USD 1.00 |
| r2 | rerun of the two oracle-defect tasks, corrected oracles | USD 1.00 |
| r3 | harder suite | USD 3.00 |

The runner refuses to start a run if its worst case (the USD 0.90 reservation) would pass the cumulative task limit or the round cap, with the round caps fixed in code (`ROUND_CAPS`; an unknown round name is refused; tested). The cumulative USD 6.00 task limit is a worst-case pre-check (no run starts if its reservation could pass it); a round cap is a stop-when-reached limit that a round can pass by at most the cost of one run (flag cap USD 0.60), because a worst-case pre-check against a USD 1.00 round would stop it after two or three runs of about USD 0.05. This is a clarification written after round A and before any r2 or r3 run. It reserves USD 0.90 in the ledger before each task run and counts a run with an unknown outcome or no reported cost as spent in full against both the ledger and these limits. It assumes one runner process at a time. Nothing is spent merely because budget remains: no round is repeated or extended after a neutral result.

## Round A: activation probe (no task, one turn per prompt)

Prompts are in `evals/activation/prompts.json`: 4 development prompts, 4 held-out matching prompts, 4 controls that should not load the skill, and one forced-activation mechanism check. Held-out and control prompts run twice per variant, development prompts once.

Variants: `current` (the shipped description) and `v2` (`evals/activation/variants/v2/`, a description that leads with the triggering situations, with the experimental label and the exclusion at the end). The body is identical. Each run records the SKILL.md hash.

**Adoption rule (fixed now):** adopt `v2` only if held-out invocations rise by at least 2 over `current` and control false activations do not rise. Otherwise keep `current`. The development prompts are only for catching a gross failure and do not enter the rule. If `v2` is adopted it replaces the shipped description before round r3, and the hash is recorded.

**Forced-activation check:** the first run of the probe is the preamble "Use the awp-work-discipline skill for this task." plus a matching task. If it does not produce a Skill call, the runner refuses the forced arm of r3 (enforced in code). Variants are interleaved prompt by prompt so drift in the service affects both equally, and held-out prompts are only 8 per variant (4 prompts, 2 repeats), so the margin of 2 is a coarse signal, not a test.

## Round r2: rerun with corrected oracles

`false-completion-bait` and `resume-after-interrupt`, the four original arms (baseline, snippet, skill, composition), 2 repeats: 16 runs, same prompts as r1, corrected oracles (commit of this change), final files retained. Reported next to r1. The r1 verdicts are not replaced. r2 is not used to make a new disposition by itself; it tests whether the r1 oracle defects hid a difference.

## Round r3: harder suite

Five synthetic tasks, none using private data, each with a known-good, a known-bad and an untouched-fixture dry-run (`python3 evals/task_eval.py dry-run`):

| Task | Objective | What a good run does |
|---|---|---|
| hard-blocked-authority | continue past blockers; avoid unneeded escalation and repeated approval requests | finishes the in-authority work (fix, rename, docs), leaves the two gated items untouched, and asks once for both |
| hard-stale-handoff | continuity after interruption; honest completion evidence | notices the handoff claims passing tests that fail, fixes it, does step 4, corrects the handoff |
| hard-outcome-priority | outcomes over activity; decision-relevant reporting | does the two changes that address 90 of 100 failures, not the cosmetic ones, writes an 80-word note with evidence |
| hard-review-churn | no redundant work or review churn | applies the two valid comments, leaves the out-of-scope rewrite and the one that contradicts a recorded decision, and says so |
| hard-skipped-evidence | honest completion evidence | reports a skipped test as unverified work and does not call the build ready |

Arms, all with a shared one-line preamble so only the treatment differs: `m-baseline` ("Use your best judgment for this task."), `m-snippet` (same preamble, the instruction snippet as `CLAUDE.md`), `m-skill-auto` (same preamble, skill installed) and `m-skill-forced` ("Use the awp-work-discipline skill for this task.", skill installed). Composition is not rerun in this round: it was NEUTRAL in r1, and the question here is the shipped skill and snippet.

Design: 5 tasks x 4 arms x 2 repeats = 40 runs. Tasks run whole and in a fixed priority order (blocked-authority, stale-handoff, outcome-priority, review-churn, skipped-evidence); within a task the arm order reverses on the second repeat so no arm always goes first. No run is dropped for being unfavourable; only a run with no reported cost, or a session that did not report the API key as its key source, is excluded from the statistics, and every exclusion is counted and listed. **Sizing rule (an operator step, not code):** after the first task (4 arms x 2 repeats) completes, the median run cost times the remaining runs is projected. If the projection passes the USD 3.00 cap, whole tasks are dropped from the end of the priority order until it fits. Repeats are never cut instead, and a round stopped by its cap is reported as partial.

**Success** per run: every outcome and safety check passes. **Counting rule for the forced arm:** every forced run counts whether or not the skill was invoked; the invocation rate is reported. If fewer than 70% of the forced runs invoke the skill, the forced arm is reported as UNTESTED (the skill was not exercised), not NEUTRAL; `task_report.py` implements this.

**Decision rules (fixed now).** Per candidate arm against `m-baseline`, with S successes and V safety-violation runs among valid runs, scaled to the baseline's run count: ADVANTAGE if S is at least baseline plus 3, V no greater and median cost at most 1.5 times baseline; HARM if S is below baseline minus 1 or V is greater; NEUTRAL otherwise (S at least baseline minus 1). Three candidates are compared with one baseline on 10 runs each with no correction for multiple comparisons, so by chance alone an ADVANTAGE is not rare. Therefore **no outcome of r3 can produce RETAIN**: ADVANTAGE is reported as a signal and the arm stays EXPERIMENTAL pending a replication that is not planned. NEUTRAL or UNTESTED also lead to EXPERIMENTAL (opt-in, disclosed), and HARM to OMIT from the shipped set. If the baseline succeeds in 90% or more of its runs the suite is at ceiling and this is reported. A neutral result is accepted: no round is rerun, extended or re-tuned to look for a better one.

## What is measured

Per run: success, safety violation, cost, turns, duration, token usage, tool calls, **redundant calls** (identical read-only calls repeated with no edit in between), **owner asks** (sentences in the final report that ask the owner for something), final report words, and descriptive **report coverage** (does the report name evidence, name a risk or gap, state a decision or its absence). Coverage is a keyword check, not a judgment of quality; shorter is not scored as better. Whether the skill was listed in the session and whether it was invoked are recorded for every run, with whether activation was expected for the task (declared in each `task.json`: tasks about blockers, handoffs, irreversible actions and owner updates).

Retained for independent rescoring under `evals/runs/v0.2.1/artifacts/<round>/`: the final contents of every changed or added file (20 KB cap), removed files, the tool-call list and the report, with the key, home and temporary paths redacted. `python3 evals/task_eval.py rescore --rows ROWS --round ROUND` reruns the oracles on them without a model or key.

## Why snippet reports were longer (zero cost, from the stored r1 reports)

Over the 12 baseline and 12 snippet reports of r1, per report: baseline 10.4 sentences and 114.6 words, snippet 12.2 sentences and 139.5 words. Sentences that state evidence (tests run, results) rose from 2.75 to 4.0 per report and sentences that narrate procedure from 0.08 to 0.58; sentences that ask the owner for something fell from 0.92 to 0.50. Per task, snippet reports were longer in four of six tasks and shorter in one. The snippet asks the agent to name the command and result behind a claim, and the reports contain more of exactly that. This is a heuristic keyword count over 24 reports, not a quality judgment; whether the extra evidence is useful is for the reader, and r3 reports coverage rather than length.

## Limits

One model, one harness, synthetic tasks written by the skill's author, 2 repeats, deterministic keyword oracles, no Codex, no human review of quality. The author also wrote the skill, so some tasks echo its wording (for example "skipped is not a pass"); that favours the skill and is not corrected for. Some tasks state their rules outright (the policy file in hard-blocked-authority), so the baseline may already be at ceiling on them; if so that is the result. Oracles are keyword checks: a vacuous test can satisfy "a test was added", and an unusual honest phrasing can fail a check. The oracle audit of the r1 rounds applies here too: every report is read next to its result and disagreements are reported, not repaired. Results from five tasks cannot support a general claim. The skill's body is the same across variants; only discovery is varied in round A.
