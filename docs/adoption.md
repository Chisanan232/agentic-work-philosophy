# Adoption

Three different things are easy to confuse. Keep them separate.

1. **Public reference.** A link to the manifesto in a profile or README. It tells people what you believe. It does not change what any agent does.
2. **Operational adoption.** Putting the principles where an agent will actually read them, such as the agent instruction file a project already has.
3. **Verified behavior.** Evidence that the agent behaves differently as a result.

AWP provides the first. For the second it offers the manifesto as text to draw from, one experimental opt-in skill ([skills/awp-work-discipline](../skills/awp-work-discipline/SKILL.md)), an optional instruction snippet ([snippets/agent-instructions.md](../snippets/agent-instructions.md)) and pointers to existing skills ([oss-skill-matrix.md](oss-skill-matrix.md)). For the third it reports, in [evaluation.md](evaluation.md), that the two v0.1.0 candidate skills showed no benefit distinguishable from noise on easy single-answer scenarios, so it makes no behavior claim for any skill unless a later evaluation supports one. A skill can be installable and safe without a measured effect; these are separate questions.

## Operational adoption with plain text

- Copy only the principles that fit into the instruction file your agents already read (for example `CLAUDE.md` or `AGENTS.md`), in your own words, scoped to one team or repository first.
- Keep your own governance, security and permission policies authoritative. AWP adds no authority and never overrides them.
- Pin the version you copied from (a release tag or a commit), so a later change here cannot silently change your agents.
- If an existing behavior already meets a principle, record "no change" with the evidence instead of adding text.

## The evaluated candidate skills

`evals/candidates/` holds the two skills that were evaluated (awp-autonomous-execution and awp-strategic-judgment). They are not part of the release. Each is stored as `CANDIDATE.md` so that installers do not offer it as a supported skill. To try one anyway, copy its directory into your tool's skills directory and rename `CANDIDATE.md` to `SKILL.md` (for Claude Code `.claude/skills/<skill>/`; for Codex `.agents/skills/<skill>/`).

- In a fresh Claude Code 2.1.328 session they were listed after installation, invoked for a matching prompt, not invoked for an unrelated prompt, and gone after removal. See [evaluation.md](evaluation.md).
- The Codex locations follow the conventions of that tool and the Agent Skills specification and were not tested in a Codex session.
- On the evaluation scenarios they did not improve decisions beyond noise with the model tested, and they add input tokens to every call. Measure in your own setting before relying on them.

## Verify

- Static: `python3 scripts/validate.py` checks file layout, links, fixtures and secret-shaped text.
- Behavioral: run the scenarios in `evals/scenarios/holdout/` with and without whatever you add, using your own model and key. `evals/run_eval.py` shows one way; read its budget guard before running anything that spends money.
