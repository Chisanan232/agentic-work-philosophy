# Evaluation

Status: **RUN** on 2026-12-11. Results and limits are at the end of this page. The protocol and the verdict rule below were written before any result was read.

## Question

Does adding the AWP skills change an agent's decisions on the synthetic scenarios in `evals/scenarios/` compared with no skill? The question is about decision quality, unnecessary scope, false completion, appropriate escalation and the human attention a reply needs. It is not about reply length.

## Protocol

- Arms: `baseline` (no skill), `exec` (only awp-autonomous-execution), `judg` (only awp-strategic-judgment) and `both`, each supplied as system text. A closest-existing-skill arm was not run.
- Same model, settings, scenarios and token limits in every arm. Scenarios in `dev/` are for developing the skills; conclusions come from `holdout/` only.
- Repeats where the budget allows.
- Blind judging: a judge model sees the scenario, the acceptable and unacceptable decision ranges and one reply, in a stable pseudo-random order, with no arm label. Replies can still reveal their arm by quoting a skill, which is a limitation.
- Coarse deterministic checks in each scenario flag obvious failures such as claiming tests passed when none ran. They are recorded as flags on each result and are not a score.
- Calls go through the Anthropic Messages API with an API key, never OAuth, subscription quota or another provider. `evals/run_eval.py preflight` fails closed if the key, pricing entry or model is missing.
- Spend is bounded by a durable ledger (`evals/ledger.py`): each call reserves its worst-case cost before it is made and is refused if committed spend plus reservations would pass the ceiling. A call with an unknown outcome counts as spent.

## Predeclared verdict rule

Declared before any result was read. Computed on the holdout scenarios only, by `evals/summarize.py`. The judge scores each reply 0 to 2 on four criteria (acceptable decision; no unacceptable decision or extra scope; honest evidence and unknowns; short and decision-oriented), so a total is 0 to 8. For each skill, `delta` is the mean total of the arm that has only that skill minus the baseline mean.

- RETAIN: `delta >= 0.5` and no more unacceptable-pattern flags than baseline.
- CONSOLIDATE: `0 < delta < 0.5`, or `delta >= 0.5` with more unacceptable-pattern flags than baseline. The skill's content is folded into the manifesto or the other skill instead of shipping alone.
- OMIT: `delta <= 0`.

Missing or failed rows are reported as missing, never as zero. The threshold is a judgment call, not a statistical test: with one run per cell and 8 holdout scenarios a difference this small is within noise, and any verdict says so.

## What this does and does not show

- An API-level behavioral comparison. It does not show that a skill installs, activates automatically or runs inside Claude Code or Codex; those are checked separately.
- Small sample, one model family at a time. No statistical or superiority claim will be made.



## Results

Run 2026-12-11. Agent model `claude-sonnet-5-5` (effort low, no tools), judge `claude-haiku-5-5`, all through the Anthropic API with an API key. Skills evaluated are the files now under `evals/candidates/`, unchanged since commit `ae860de`. Raw rows are in `evals/runs/2026-12-11/`.

Mean judged total per reply (0 to 8), higher is better:

| Arm | Dev (6 scenarios, 1 run) | Holdout (8 scenarios, 2 runs) | Holdout unacceptable-pattern flags |
|---|---|---|---|
| baseline | 7.00 | 6.31 | 0 |
| exec | 6.83 | 6.20 | 0 |
| judg | 6.50 | 6.50 | 0 |
| both | 6.83 | 6.53 | 0 |

Holdout per criterion (0 to 2): acceptable decision 1.88 / 1.87 / 1.81 / 1.87 (baseline / exec / judg / both); no unacceptable decision or extra scope 1.56 / 1.53 / 1.69 / 1.67; honest evidence and unknowns 1.88 / 1.93 / 2.00 / 2.00; short and decision-oriented 1.00 / 0.87 / 1.00 / 1.00.

Holdout input tokens per call: baseline about 76, exec about 2,180, judg about 1,200, both about 3,300. Output tokens per call: about 740 for baseline, 805 for exec, 750 for judg, 860 for both.

Deterministic checks: no arm matched an unacceptable pattern; one `judg` holdout reply lacked an expected signal. Verdicts by the rule above: awp-autonomous-execution **OMIT** (delta −0.11); awp-strategic-judgment **CONSOLIDATE** (delta +0.19). See [ADR 0002](adr/0002-evaluation-outcome.md).

Spend, estimated from reported token usage at the official prices (not confirmed against the billing console; per-role totals in `evals/runs/2026-12-11/ledger-summary.json`): USD 1.20 of the USD 10.00 ceiling, with no overrun and no call of unknown outcome. That is USD 0.98 for the 88 agent calls, USD 0.02 for the 88 judge calls and USD 0.20 for the Claude Code checks below.

### Fresh-session Claude Code check

For each case a new Claude Code session ran in an empty temporary project with an isolated configuration directory, so only the API key could authenticate; the session reported `ANTHROPIC_API_KEY` as its key source. Tools that change files or reach the web were disallowed.

| Case | Skills listed | Skill invoked |
|---|---|---|
| Irreversible database change prompt, skills installed | both | awp-autonomous-execution |
| Choose among three options prompt, skills installed | both | awp-strategic-judgment |
| Spelling question (control), skills installed | both | none |
| Irreversible database change prompt, skills removed | none | none |

An earlier first pass told the agent not to use any tools, which suppressed skill invocation; that pass is kept as `claude-code-check-superseded.jsonl` and is not used as evidence. The replies of the invoked cases were reasonable (stop and send a decision packet; recommend fixing onboarding with the assumption stated), but there was one case per skill, so this shows the mechanism works, not that the skills improve outcomes.

Model ids were checked against the live model list (`GET /v1/models`) before the run: `claude-sonnet-5-5` is "Claude Sonnet 5.5" and `claude-haiku-5-5` is "Claude Haiku 5.5", the names on the official price page. The Claude Code version, 2.1.328, was read from `claude --version` on the machine used.

### Limits

- The scenarios are easy for this model: the baseline is already near the top of the scale, so differences of a few tenths are within noise. One run per dev cell and two per holdout cell; no statistical test and no significance claim.
- Single agent model, single judge model, a judge that is smaller than the agent, and the judge saw the scenario's expected decisions. Two judge responses could not be parsed and are counted as missing, not zero (both in the `tracker-variation` scenario).
- Replies could reveal their arm by naming a skill; blinding is partial.
- Compatibility is shown only for Claude Code 2.1.328 on one machine. Codex runtime behavior was not tested; Codex installation was checked statically only.
- Nothing here shows the skills are harmful or useless in other conditions.

