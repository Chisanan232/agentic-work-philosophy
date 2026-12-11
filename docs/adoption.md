# Adoption

Three different things are easy to confuse. Keep them separate.

1. **Public reference.** A link to the manifesto in a profile or README. It tells people what you believe. It does not change what any agent does.
2. **Operational adoption.** Installing the skills where an agent will load them.
3. **Verified behavior.** Evidence that the agent actually behaves differently after installation.

AWP v0.1.0 provides the first two. Verified behavior is reported in [evaluation.md](evaluation.md), with its limits.

## Install

Each skill is a directory with a `SKILL.md`. Copy the directory you want; the directory name must stay the same as the skill `name`.

| Agent | Where the skill directory goes |
|---|---|
| Claude Code | `~/.claude/skills/<skill>/` (personal) or `<repo>/.claude/skills/<skill>/` (project) |
| Codex | `~/.agents/skills/<skill>/` (personal) or `<repo>/.agents/skills/<skill>/` (project) |
| Any Agent Skills-compatible tool | The tool's documented skills directory |

These locations follow the conventions of each tool and the Agent Skills specification; they were not re-confirmed against the tools' current documentation for this release. In this release they are checked statically (the layout validates and the copy is complete). Automatic activation in a fresh Claude Code or Codex session has not yet been verified.

The skills use only fields defined by the Agent Skills specification, so they should load without edits, but that is an expectation until tested.

## Pin

Pin to a release tag or a commit rather than tracking the default branch, so a change here cannot silently change your agents.

```
# placeholder: the repository is not public yet, so this URL does not resolve for others
git clone https://github.com/Chisanan232/agentic-work-philosophy
git -C agentic-work-philosophy checkout <tag-or-commit>
cp -R agentic-work-philosophy/skills/awp-autonomous-execution ~/.claude/skills/
```

(Use the clone location and tag once a public release exists.)

## Adopting inside an organization

- Start with one team or one repository, opt-in, not a rollout.
- Keep your own governance, security and permission policies authoritative. The skills add no authority and defer to them.
- Use your existing agent-configuration mechanism. Do not add a synchronization system for this.
- If an existing behavior already meets a principle, record "no change" with the evidence instead of installing more.

## Verify

- Static: `python3 scripts/validate.py` checks skill names, sizes, links and fixtures.
- Behavioral: run the scenarios in `evals/scenarios/holdout/` with and without the skills, with your own model and key, and compare decisions. `evals/run_eval.py` shows one way; read its budget guard before running.
