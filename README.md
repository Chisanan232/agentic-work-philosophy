# Agentic Work Philosophy (AWP)

*Think deeply. Do only what matters.*

A personal work philosophy for the agentic era, by [Chisanan232](https://github.com/Chisanan232). Coding agents make producing work cheap. They do not make validating it, maintaining it, or choosing the right thing cheap. AWP is about spending effort and human attention where they change the outcome.

**Status: v0.2.1.** The manifesto is unchanged from v0.1.0. v0.2.1 adds optional ways to try it: pointers to existing skills and one experimental skill. No benefit has been measured for any of them: three evaluation rounds ([v0.1.0](docs/evaluation.md), [v0.2.0](docs/evaluation-v0.2.md), [v0.2.1](docs/evaluation-v0.2.1.md)) showed no difference from doing nothing, and the skill rarely loads by itself. They are offered as opt-in and labelled experimental. (A `v0.2.0` tag exists from before the audit and was never released; use v0.2.1.)

## Try it (optional)

The manifesto stands alone. If you agree with it and want to try it in an agent you already use, pick one path. Nothing is global by default, and each path is removed by deleting what it added. Details, pinning and removal are in [docs/adoption.md](docs/adoption.md).

```bash
# 1. Reuse existing skills for subtraction and verification, pinned (no AWP code involved)
DISABLE_TELEMETRY=1 npx skills@1.10.1 add Chisanan232/requirement-zero@f8464c71b97935d65b252beeef22381b3715c6af --skill requirement-zero --skill codebase-zero -a claude-code -a codex

# 2. The experimental AWP skill (opt-in; no measured effect; name it to use it)
DISABLE_TELEMETRY=1 npx skills@1.10.1 add Chisanan232/agentic-work-philosophy@v0.2.1 --skill awp-work-discipline -a claude-code -a codex
```

Preview what an install would add with `--list` instead of `--skill`. Remove with `npx skills remove <name>`.

## What is here

| | |
|---|---|
| [MANIFESTO.md](MANIFESTO.md) | The ten principles: what, why, tradeoff, example. Readable without any skill. This is the main deliverable. |
| [evals/](evals/README.md) | Synthetic decision scenarios (dev and holdout), a budget-guarded runner, the recorded runs, and the two evaluated candidate skills under `evals/candidates/`. |
| [docs/related-work.md](docs/related-work.md), [ADR 0001](docs/adr/0001-scope-freeze.md), [ADR 0002](docs/adr/0002-evaluation-outcome.md) | What existing skills already cover, the scope choice, and why the evaluated skills are not in the release. |
| [evals/candidates/awp-work-discipline](evals/candidates/awp-work-discipline/CANDIDATE.md) | One experimental opt-in skill. No effect has been measured for it, and it is rarely chosen automatically; name it to use it. |
| [docs/adoption.md](docs/adoption.md) | How to adopt the philosophy, pin it, and what was and was not verified. |
| [docs/release-readiness.md](docs/release-readiness.md), [v0.2.1](docs/release-readiness-v0.2.1.md) | What has passed, what has not run, and why. |

AWP deliberately does not rebuild what exists. For challenging whether something should be built, and for completion gates, use existing skills such as [requirement-zero](https://github.com/Chisanan232/requirement-zero) and [superpowers](https://github.com/obra/superpowers).

## The idea in one journey

Read the manifesto, put the principles that fit into your own agent instructions, and the agent then discovers the project's existing context and authority, challenges whether the work is needed, does the sufficient thing, verifies it, records the durable facts in the system you already use, and tells you only the outcome, the evidence, the material risks and the decisions that are yours. The next session resumes from that record.

## Not

Not a methodology, a framework, a service, or a product. No dependencies, no runtime, no tracker requirement. It never overrides your policies, permissions or review rules.

## License

[MIT](LICENSE). Contributions: see [CONTRIBUTING.md](CONTRIBUTING.md).
