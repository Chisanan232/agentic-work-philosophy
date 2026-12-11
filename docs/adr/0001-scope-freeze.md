# ADR 0001: v0.1.0 scope freeze

Status: accepted, 2026-12-11. The two-skill part is superseded by [ADR 0002](0002-evaluation-outcome.md) after the evaluation in [evaluation.md](../evaluation.md).

## Context

AWP began with three candidate skills: strategic-judgment, autonomous-execution, outcome-and-evidence. [Related work](../related-work.md) shows which behaviors existing public skills already provide.

## Decision

Ship:

1. The complete ten-principle manifesto (`MANIFESTO.md`). This is the primary deliverable and needs no skill.
2. `awp-autonomous-execution`: the combined authority, reversibility and materiality rubric with a decision packet; the human-versus-agent information split; continuing independent work when blocked; and the WHY / WHAT / DECISION / STATE / EVIDENCE / NEXT record shape as a reference file. It points to existing skills for the evidence gate.
3. `awp-strategic-judgment`: choosing the single highest-leverage investment and weighing product, market and business tradeoffs. It points to requirement-zero and codebase-zero for necessity challenge.

Do not ship:

- `outcome-and-evidence` as a skill. The evidence gate and state vocabulary exist in superpowers and agentic-rust-engineering. The record shape moves into skill 2.
- Any runtime, adapter, service, dependency, or tracker integration.

## Consequences

- Two skills instead of three: the third candidate was merged into the second.
- Both skills are candidates, not commitments: the evaluation decides retain, consolidate or omit. A skill that shows no benefit is removed from the release.
- The justification that a gap exists rests on absence in the files read. It is a hypothesis and the manifesto makes no novelty claim.
- Skills use only Agent Skills spec fields so they install in Claude Code and Codex without changes.
- Skill names carry the `awp-` prefix because a bare "awp" collides with unrelated projects.
