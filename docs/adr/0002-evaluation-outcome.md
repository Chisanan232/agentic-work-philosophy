# ADR 0002: v0.1.0 ships the manifesto only

Status: accepted, 2026-12-11. Supersedes the "two candidate skills" part of [ADR 0001](0001-scope-freeze.md).

## Context

ADR 0001 shipped the manifesto plus two skills as candidates, to be kept only if an evaluation showed a benefit. The rule for keeping them was written into [evaluation.md](../evaluation.md) before any result was read.

## Evidence

Results and limits are in [evaluation.md](../evaluation.md). In short, on 14 synthetic scenarios with claude-sonnet-5-5 as the agent and a blind judge:

- Without any skill the agent already scores 6.3 of 8 on the holdout scenarios and 7.0 of 8 on the dev scenarios, so there is little room for a skill to help.
- `awp-autonomous-execution` alone: holdout delta −0.11 against baseline.
- `awp-strategic-judgment` alone: holdout delta +0.19.
- No arm matched a deterministic unacceptable-pattern flag.
- Both skills install, are discovered and are invoked by a fresh Claude Code session for a matching prompt, are not invoked for an unrelated prompt, and disappear on removal. This shows the mechanism works for these two prompts (one case per skill). The decision evaluation shows no benefit distinguishable from noise on these scenarios; strategic judgment scored slightly higher (+0.19), with better scope scores, within noise.
- The skills add about 1,200 (strategic judgment) to 2,200 (autonomous execution) input tokens per call. Autonomous execution also produced about 9% longer replies, and the judged brevity criterion did not improve for any arm.

## Decision

By the predeclared rule:

- `awp-autonomous-execution`: **OMIT** from the release.
- `awp-strategic-judgment`: **CONSOLIDATE**. Its useful content (state the outcome, find the bottleneck, say what you are not doing) is folded into principle 1 of the manifesto.
- v0.1.0 ships the manifesto, the related-work audit, the evaluation scenarios and the budget-guarded runner. It ships no installable skills.
- The two skills stay in the repository under `evals/candidates/` so the evaluation can be reproduced and the skills can be tried. They are not part of the release and are not advertised as installable.

## Consequences

- This applies principle 10 to AWP itself: a rule that shows no benefit is retired.
- It does not show that the skills are useless. The scenarios are easy for a strong model, one model was tested, the judge was a single smaller model, and there is one or two runs per cell. A harder scenario set, other models, or long multi-step tasks could give a different answer. Revisit then.
- The skills' gap analysis in [related-work.md](../related-work.md) stands as an observation about other repositories; it was not enough to justify a skill.
