# Adoption

Three different things are easy to confuse. Keep them separate.

1. **Public reference.** A link to the manifesto in a profile or README. It tells people what you believe. It does not change what any agent does.
2. **Operational adoption.** Putting the principles where an agent can load them: an installed skill or instruction.
3. **Verified behavior.** Evidence that the agent behaves differently as a result.

AWP provides the first, and for the second the optional choices below. For the third it reports what was measured in [evaluation.md](evaluation.md), [evaluation-v0.2.md](evaluation-v0.2.md) and [evaluation-v0.2.1.md](evaluation-v0.2.1.md): **no benefit was found for any option**. A skill can be installable and safe without a measured effect; the two are separate questions.

## Choose what you want

Everything is optional and project-local by default. Nothing needs Jira, a particular model or any service.

| Choice | What it is | Status | Principles |
|---|---|---|---|
| A. Read the manifesto | [MANIFESTO.md](../MANIFESTO.md) | stable | all |
| B. Reuse existing skills | requirement-zero, codebase-zero, verification-before-completion at pinned commits ([oss-skill-matrix.md](oss-skill-matrix.md)) | maintained by their authors; no benefit measured here either | 2, 5, 10 |

You can take any subset. AWP's own experimental skill (`awp-work-discipline`) and an earlier instruction snippet are no longer offered: neither showed a benefit, and the skill is rarely chosen by the agent unless named ([ADR 0006](adr/0006-omit-the-skill.md), [ADR 0005](adr/0005-v0.2.1-dispositions-and-adoption-design.md)). Both remain under `evals/candidates/`, unchanged, and are not offered by the installer. The skill can still be installed from the earlier `v0.2.1` tag.

## Install

Requires Node 22.20 or later for the installer. The open [`skills`](https://github.com/vercel-labs/skills) installer is the only tool involved; AWP adds none. Set `DISABLE_TELEMETRY=1`: by default the installer reports anonymous usage and checks a public audit service.

```bash
# B. existing skills, pinned by commit
DISABLE_TELEMETRY=1 npx skills@1.10.1 add Chisanan232/requirement-zero@f8464c71b97935d65b252beeef22381b3715c6af --skill requirement-zero --skill codebase-zero -a claude-code -a codex
DISABLE_TELEMETRY=1 npx skills@1.10.1 add obra/superpowers@22f0b463e7a5e579904dd6211a520321035526f7 --skill verification-before-completion -a claude-code -a codex
```

- **Scope.** The installer works on the current project. Without `-g` nothing outside the project is touched. It places the skill in `.agents/skills/<name>` (read by Codex) and links it into `.claude/skills/<name>` (read by Claude Code), and writes `skills-lock.json`.
- **Pin.** `@<tag-or-commit>` installs that exact version and the lock file records the commit. Commit `skills-lock.json` so teammates get the same version. `npx skills update` is the only thing that moves it.
- **Manual alternative.** Clone the skill's repository at the pinned commit and copy its skill directory into `.claude/skills/` (Claude Code) or `.agents/skills/` (Codex).
- The evaluated candidates and the retired snippet are stored under `CANDIDATE.md` or `SNIPPET.md` names and are not offered by the installer. This repository offers no skill: `--list` against it reports none.

## First use

Inspect the effect yourself: run the same task with and without the addition and compare what you care about (correct result, unrequested changes, how you were reported to, cost). `python3 evals/task_eval.py dry-run` and [evaluation-v0.2.1.md](evaluation-v0.2.1.md) show one way, with your own key and your own budget. Skills you reuse do not load by themselves reliably either; name the skill in your request if you want it.

## What changes and what does not

- A skill adds text to what the agent may read: its description is always listed, its body loads when it is used. Measured for the AWP skill in the first evaluation round, whole tasks used about 3% more input tokens; the reused skills are their authors'.
- It adds no tools, no permissions and no automatic action from AWP. AWP ships no code that runs in your project.

## Remove and roll back

```bash
npx skills remove requirement-zero           # also: codebase-zero, verification-before-completion
```

This deletes the skill from the project (if you installed `awp-work-discipline` from the `v0.2.1` tag, `npx skills remove awp-work-discipline` removes it); the empty `.agents/` and `.claude/` skill directories and `skills-lock.json` may remain and are safe to delete. To go back to an earlier version, install again with an earlier tag (the lock file and the installed content move to that version).

## The evaluated candidates

`evals/candidates/` holds the skills that were evaluated (awp-autonomous-execution, awp-strategic-judgment and awp-work-discipline) and the retired snippet. They are not offered by the installer at this version (the skill was part of the `v0.2.1` tag). They showed no benefit distinguishable from noise and add tokens to every call; see [evaluation.md](evaluation.md) and [evaluation-v0.2.1.md](evaluation-v0.2.1.md).

## What was verified

- Static: `python3 scripts/validate.py` checks layout, links, fixtures and secret-shaped text, and that only `skills/<name>/` contains a `SKILL.md`.
- Install, list, remove and roll back with `skills` 1.10.1 were run in clean temporary projects, including the reused skills at their pinned commits and `--list` against this repository at the candidate commit (no skill offered); see [release-readiness-v0.2.2.md](release-readiness-v0.2.2.md). The earlier `v0.2.1` skill install, activation checks and removal are recorded in [release-readiness-v0.2.1.md](release-readiness-v0.2.1.md).
- Codex discovery was not tested in a Codex session. No benefit from any option was measured.
