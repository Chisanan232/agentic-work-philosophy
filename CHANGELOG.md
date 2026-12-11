# Changelog

## Unreleased (toward v0.2.0)

- `skills/awp-work-discipline`: one experimental, opt-in skill (proceed or escalate, keep going past a blocker, report as outcome and decision, record sized to risk). No effect has been measured for it yet; see [docs/adoption.md](docs/adoption.md).
- `snippets/agent-instructions.md`: an optional short block for `CLAUDE.md` or `AGENTS.md`.
- The two v0.1.0 candidates are now stored as `CANDIDATE.md` so installers such as `npx skills add` do not offer them. Their content and results are unchanged.
- `scripts/validate.py` rejects a `SKILL.md` anywhere except `skills/<name>/`.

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
