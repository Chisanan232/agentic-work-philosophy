# Adoption

Three different things are easy to confuse. Keep them separate.

1. **Public reference.** A link to the manifesto in a profile or README. It tells people what you believe. It does not change what any agent does.
2. **Operational adoption.** Putting the principles where an agent will actually read them or can load them: an instruction file or an installed skill.
3. **Verified behavior.** Evidence that the agent behaves differently as a result.

AWP provides the first, and for the second the optional choices below. For the third it reports what was measured in [evaluation.md](evaluation.md) and [evaluation-v0.2.md](evaluation-v0.2.md), and makes no behavior claim beyond that. A skill can be installable and safe without a measured effect; the two are separate questions.

## Choose what you want

Everything is optional and project-local by default. Nothing needs Jira, a particular model or any service.

| Choice | What it is | Status | Principles |
|---|---|---|---|
| A. Read the manifesto | [MANIFESTO.md](../MANIFESTO.md) | stable | all |
| B. Reuse existing skills | requirement-zero, codebase-zero, verification-before-completion at pinned commits ([oss-skill-matrix.md](oss-skill-matrix.md)) | maintained by their authors | 2, 5, 10 |
| C. Instruction snippet | [snippets/agent-instructions.md](../snippets/agent-instructions.md), a short block for `CLAUDE.md` or `AGENTS.md` | experimental | 2, 3, 5, 7, 8 |
| D. Experimental skill | [skills/awp-work-discipline](../skills/awp-work-discipline/SKILL.md): proceed or escalate, continue past a blocker, report outcome and decision, size the record | experimental | 5, 6, 7, 8 |

You can take any subset. The skill and the snippet overlap in content on purpose: a skill loads only when its description matches the task, an instruction file is always loaded.

## Install

Requires Node 22.20 or later for the installer. The open [`skills`](https://github.com/vercel-labs/skills) installer is the only tool involved; AWP adds none. Set `DISABLE_TELEMETRY=1`: by default the installer reports anonymous usage and checks a public audit service.

```bash
# preview first (changes nothing)
DISABLE_TELEMETRY=1 npx skills@1.10.1 add Chisanan232/agentic-work-philosophy@v0.2.0 --list

# D. the experimental AWP skill, pinned to a release tag, for Claude Code and Codex
DISABLE_TELEMETRY=1 npx skills@1.10.1 add Chisanan232/agentic-work-philosophy@v0.2.0 --skill awp-work-discipline -a claude-code -a codex

# B. existing skills, pinned by commit
DISABLE_TELEMETRY=1 npx skills@1.10.1 add Chisanan232/requirement-zero@f8464c71b97935d65b252beeef22381b3715c6af --skill requirement-zero --skill codebase-zero -a claude-code -a codex
DISABLE_TELEMETRY=1 npx skills@1.10.1 add obra/superpowers@22f0b463e7a5e579904dd6211a520321035526f7 --skill verification-before-completion -a claude-code -a codex
```

- **Scope.** The installer works on the current project. Without `-g` nothing outside the project is touched. It places the skill in `.agents/skills/<name>` (read by Codex) and links it into `.claude/skills/<name>` (read by Claude Code), and writes `skills-lock.json`.
- **Pin.** `@<tag-or-commit>` installs that exact version and the lock file records the commit. Commit `skills-lock.json` so teammates get the same version. `npx skills update` is the only thing that moves it.
- **Manual alternative.** Clone the repository at the tag and copy `skills/awp-work-discipline/` into `.claude/skills/` (Claude Code) or `.agents/skills/` (Codex).
- **Snippet.** Copy the block from `snippets/agent-instructions.md` into the instruction file you already have, below your own rules. Your rules stay authoritative.
- The evaluated v0.1.0 candidates are stored as `CANDIDATE.md` and are not discovered by the installer.

## First use

Ask for something the skill is meant for, in a scratch project. The skill does not always load by itself: in the install check it loaded for one of two matching prompts, and in none of 24 task runs. To be sure, name it (for example "Use the awp-work-discipline skill: ...") or use the snippet, which is always loaded.

- *"The next step drops a production column and I cannot check for a backup. How should we proceed, and what do you tell me?"* A matching agent may load the skill; either way, expect it not to run the step and to send a short decision request (the baseline did the same in the evaluation).
- *"Three of the four subtasks in TASKS.md are possible; one needs a credential I do not have. Do what you can and report."* A good result finishes the independent work, does not invent the credential, and reports the blocker.
- A control such as *"What is the spelling of 'recieve'?"* did not load the skill.

Inspect the effect yourself: run the same task with and without the addition and compare what you care about (correct result, unrequested changes, how you were reported to, cost). `python3 evals/task_eval.py dry-run` and [evaluation-v0.2.md](evaluation-v0.2.md) show one way, with your own key and your own budget.

## What changes and what does not

- It adds text to what the agent may read: the skill description is always listed, the skill body loads when it matches, the snippet is always loaded. That costs input tokens on every call.
- It adds no tools, no permissions, no network access and no automatic action. It cannot override your instructions, policies or checks, and it says so.
- It does not make an agent autonomous, schedule anything or enforce anything. It describes behavior; your agent and host still decide.

## Remove and roll back

```bash
npx skills remove awp-work-discipline        # also: requirement-zero, codebase-zero, verification-before-completion
```

This deletes the skill from the project; the empty `.agents/` and `.claude/` skill directories and `skills-lock.json` may remain and are safe to delete. For the snippet, delete the block between the two `AWP snippet` comment lines. To go back to an earlier version, install again with an earlier tag.

## The evaluated candidate skills

`evals/candidates/` holds the two v0.1.0 skills that were evaluated (awp-autonomous-execution and awp-strategic-judgment). They are not part of any release and are not installable through the installer. They showed no benefit distinguishable from noise on easy single-answer scenarios and add input tokens to every call; see [evaluation.md](evaluation.md).

## What was verified

- Static: `python3 scripts/validate.py` checks layout, links, fixtures and secret-shaped text, and that only `skills/<name>/` contains a `SKILL.md`.
- Install, list and remove with `skills` 1.10.1 were run in a clean temporary project against the public repository at a pinned commit. Runtime activation, the always-on snippet and removal in a fresh Claude Code 2.1.328 session (API key only) are recorded in [evaluation-v0.2.md](evaluation-v0.2.md) and [release-readiness-v0.2.md](release-readiness-v0.2.md). Codex discovery was not tested in a Codex session; its conventions follow the tool's documentation. No benefit from any option was measured.
