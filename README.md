# Agentic Work Philosophy (AWP)

*Think deeply. Do only what matters.*

A personal work philosophy for the agentic era, by [Chisanan232](https://github.com/Chisanan232). Coding agents make producing work cheap. They do not make validating it, maintaining it, or choosing the right thing cheap. AWP is about spending effort and human attention where they change the outcome.

**Status: v0.1.0 candidate, pre-release.** The effect of the skills has not yet been measured; see [docs/evaluation.md](docs/evaluation.md).

## What is here

| | |
|---|---|
| [MANIFESTO.md](MANIFESTO.md) | The ten principles: what, why, tradeoff, example. Readable without any skill. This is the main deliverable. |
| [skills/awp-autonomous-execution](skills/awp-autonomous-execution/SKILL.md) | When an agent proceeds or escalates, how it keeps going when blocked, what it tells the human, and what it records. |
| [skills/awp-strategic-judgment](skills/awp-strategic-judgment/SKILL.md) | How to choose the one investment worth real effort among options that already survived a necessity check. |
| [evals/](evals/README.md) | Synthetic decision scenarios (dev and holdout) and a budget-guarded runner. |
| [docs/related-work.md](docs/related-work.md), [ADR 0001](docs/adr/0001-scope-freeze.md) | What existing skills already cover and why AWP ships only two small skills. |
| [docs/adoption.md](docs/adoption.md) | How to install, pin and verify. |
| [docs/release-readiness.md](docs/release-readiness.md) | What has passed, what has not run, and why. |

AWP deliberately does not rebuild what exists. For challenging whether something should be built, and for completion gates, use existing skills such as [requirement-zero](https://github.com/Chisanan232/requirement-zero) and [superpowers](https://github.com/obra/superpowers).

## The idea in one journey

Read the manifesto, optionally install a skill, and an agent then discovers the project's existing context and authority, challenges whether the work is needed, does the sufficient thing, verifies it, records the durable facts in the system you already use, and tells you only the outcome, the evidence, the material risks and the decisions that are yours. The next session resumes from that record.

## Not

Not a methodology, a framework, a service, or a product. No dependencies, no runtime, no tracker requirement. It never overrides your policies, permissions or review rules.

## License

[MIT](LICENSE). Contributions: see [CONTRIBUTING.md](CONTRIBUTING.md).
