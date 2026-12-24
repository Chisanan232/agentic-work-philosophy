# Changelog

## v0.2.2 (candidate, not released)

Drops AWP's own experimental skill from what the repository offers. The manifesto and its ten principles are unchanged; the evaluation evidence is unchanged. Tags `v0.1.0`, `v0.2.0` and `v0.2.1` are not moved, deleted or recreated.

### Why

Three evaluation rounds found no benefit from the skill, and it is chosen automatically in none of 24 task runs, none of 6 runs where it was expected and 1 or 2 of 6 held-out prompts ([ADR 0006](docs/adr/0006-omit-the-skill.md), [evaluation-v0.2.1.md](docs/evaluation-v0.2.1.md)). Principle 10: retire what cannot show it earns its place.

### Changed

- `awp-work-discipline` moved from `skills/` to `evals/candidates/awp-work-discipline/` (as `CANDIDATE.md`) with identical content. The installer now finds no AWP skill. `v0.2.1` still installs it.
- The evaluation harness stages the skill from the candidate location, so recorded runs and `rescore` still work. A test checks that staging and that no skill is published.
- README, adoption guide and manifesto status text describe the remaining optional path: read the manifesto, and reuse existing skills pinned by commit (requirement-zero, codebase-zero, verification-before-completion).

### Not in it

- No new evaluation and no new claim. No benefit is claimed for any option. Codex runtime was not tested.

## v0.2.1 (2026-12-13)

Optional, portable ways to try AWP, after an acceptance audit of the v0.2.0 candidate. The manifesto and its ten principles are unchanged. The `v0.2.0` tag exists from before the audit; it was never released and is not moved or deleted. Use v0.2.1.

### Adopt (all optional, project-local, removable)

- Reuse existing skills pinned by commit: requirement-zero, codebase-zero, verification-before-completion ([docs/oss-skill-matrix.md](docs/oss-skill-matrix.md)).
- `skills/awp-work-discipline`: one experimental skill (proceed or escalate, keep going past a blocker, report as outcome and decision, record sized to risk). Install with the open `skills` installer; commands, pinning, first use and removal are in [docs/adoption.md](docs/adoption.md). Name it to use it: it rarely loads on its own.

### Evidence (negative and neutral results included)

- Round r1 (v0.2.0): 48 multi-step runs, 4 arms x 6 tasks x 2 repeats. All arms succeeded in 8 of 12 runs, the baseline included; two oracle defects hit 16 runs.
- Audit rounds ([docs/evaluation-v0.2.1.md](docs/evaluation-v0.2.1.md), preregistered before any run): an activation probe, a rerun of the two defective tasks with corrected oracles, and a harder five-task suite with matched arms and a forced-activation arm. No arm beat the baseline. The skill was listed in every session, loaded on its own in none of 6 runs where it was expected and in 1 or 2 of 6 held-out probe prompts, and loaded in 11 of 11 runs when named; with it loaded, outcomes were not better.
- The instruction snippet earned an adverse preregistered verdict in the harder suite (largely an ask-counting artefact) and no benefit anywhere, so it is no longer offered. It stays under `evals/candidates/`.
- Retained final files, tool calls and reports of every audit run, with a `rescore` command that reproduces the checks without a model: `evals/runs/v0.2.1/`.
- Cumulative evaluation spend about USD 5.2 of the USD 10.00 ledger, estimated from reported usage, not confirmed on a billing console.

### Changed

- The two v0.1.0 candidates are stored as `CANDIDATE.md` so installers do not offer them. Content and results unchanged.
- `scripts/validate.py` rejects a `SKILL.md` anywhere except `skills/<name>/`.
- The task runner records rounds, skill discovery and invocation, redundant calls and owner asks, retains sanitized artifacts, and enforces its spend limits before each run.

### Not in it

- No claim that any option improves outcomes. Codex runtime was not tested. Review-churn at scale, longer tasks and other models were not tested.
- "Let the Evidence Speak" and "Signal-First" were not found as public skills and are not cited.

## v0.2.0 (tagged 2026-12-13, never released)

Candidate tagged before the audit above; it also offered an instruction snippet. Superseded by v0.2.1.

## v0.1.0 (2026-12-11)

First release. A personal work philosophy for the agentic era, by Chisanan232.

### What is in it

- `MANIFESTO.md`: the ten principles, each with what, why, tradeoff and an example, plus non-goals, adoption boundaries and limits.
- `docs/related-work.md` and ADR 0001: what existing public skills already cover, observed by reading the actual skill files.
- `docs/evaluation.md`, ADR 0002 and `evals/`: a predeclared evaluation rule, 14 synthetic decision scenarios (dev and holdout), a budget-guarded runner, the recorded 2026-12-11 run and its limits.
- `evals/candidates/`: two experimental agent skills (awp-autonomous-execution, awp-strategic-judgment), kept for reproducibility. They are not part of the release.

### What is not in it

- No installable skills. Both candidates were evaluated against a rule written beforehand. awp-autonomous-execution is omitted (holdout delta -0.11 on a 0 to 8 scale); awp-strategic-judgment is consolidated into principle 1 of the manifesto (+0.19). Neither showed a benefit distinguishable from noise on these scenarios.
- No claim that AWP improves outcomes. The evaluation was small: easy scenarios, one agent model, one smaller judge, one or two runs per cell. Spend was about USD 1.20, estimated from reported token usage and not confirmed on a billing console.
- No Codex runtime test and no larger or harder scenario set.

### Verified

- The manifesto, scenarios, runner and ledger have unit tests (54) and a validation script; every change was independently reviewed at its exact head.
- A fresh Claude Code 2.1.328 session, authenticated by API key only, listed the candidate skills after install, invoked the matching one for a matching prompt, invoked none for a control, and listed none after removal (one case per skill).

### Known limits

See [docs/release-readiness.md](docs/release-readiness.md) and [docs/evaluation.md](docs/evaluation.md).

### Removal

Nothing is installed by this repository. To remove a copied candidate skill, delete its directory from your tool's skills directory.
