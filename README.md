# Agentic Work Philosophy (AWP)

*Think deeply. Do only what matters.*

A personal work philosophy for the agentic era, by [Chisanan232](https://github.com/Chisanan232). Coding agents make producing work cheap. They do not make validating it, maintaining it, or choosing the right thing cheap. AWP is about spending effort and human attention where they change the outcome.

**Status: v0.1.0.** v0.1.0 is the manifesto plus evidence. Two candidate agent skills were evaluated and, by a rule written beforehand, were left out of the release because they showed no benefit distinguishable from noise; see [docs/evaluation.md](docs/evaluation.md).

## What is here

| | |
|---|---|
| [MANIFESTO.md](MANIFESTO.md) | The ten principles: what, why, tradeoff, example. Readable without any skill. This is the main deliverable. |
| [evals/](evals/README.md) | Synthetic decision scenarios (dev and holdout), a budget-guarded runner, the recorded runs, and the two evaluated candidate skills under `evals/candidates/`. |
| [docs/related-work.md](docs/related-work.md), [ADR 0001](docs/adr/0001-scope-freeze.md), [ADR 0002](docs/adr/0002-evaluation-outcome.md) | What existing skills already cover, the scope choice, and why the evaluated skills are not in the release. |
| [skills/](skills/awp-work-discipline/SKILL.md), [snippets/](snippets/agent-instructions.md) | One experimental opt-in skill and an optional instruction snippet. No effect has been measured for them yet. |
| [docs/adoption.md](docs/adoption.md) | How to adopt the philosophy, pin it, and what was and was not verified. |
| [docs/release-readiness.md](docs/release-readiness.md) | What has passed, what has not run, and why. |

AWP deliberately does not rebuild what exists. For challenging whether something should be built, and for completion gates, use existing skills such as [requirement-zero](https://github.com/Chisanan232/requirement-zero) and [superpowers](https://github.com/obra/superpowers).

## The idea in one journey

Read the manifesto, put the principles that fit into your own agent instructions, and the agent then discovers the project's existing context and authority, challenges whether the work is needed, does the sufficient thing, verifies it, records the durable facts in the system you already use, and tells you only the outcome, the evidence, the material risks and the decisions that are yours. The next session resumes from that record.

## Not

Not a methodology, a framework, a service, or a product. No dependencies, no runtime, no tracker requirement. It never overrides your policies, permissions or review rules.

## License

[MIT](LICENSE). Contributions: see [CONTRIBUTING.md](CONTRIBUTING.md).
