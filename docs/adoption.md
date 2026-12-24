# Adoption

Three different things are easy to confuse. Keep them separate.

1. **Public reference.** A link to the manifesto in a profile or README. It tells people what you believe. It does not change what any agent does.
2. **Operational adoption.** Putting the principles where an agent can load them: an installed skill.
3. **Verified behavior.** Evidence that the agent behaves differently as a result.

AWP provides the first, and for the second the optional choices below. For the third it reports what was measured in [evaluation.md](evaluation.md), [evaluation-v0.2.md](evaluation-v0.2.md) and [evaluation-v0.2.1.md](evaluation-v0.2.1.md): **no benefit was found for any option**. A skill can be installable and safe without a measured effect; the two are separate questions.

## Choose what you want

Everything is optional and project-local by default. Nothing needs Jira, a particular model or any service.

| Choice | What it is | Status | Principles |
|---|---|---|---|
| A. Read the manifesto | [MANIFESTO.md](../MANIFESTO.md) | stable | all |
| B. Reuse existing skills | requirement-zero, codebase-zero, verification-before-completion at pinned commits ([oss-skill-matrix.md](oss-skill-matrix.md)) | maintained by their authors; no benefit measured here either | 2, 5, 10 |
| C. Experimental skill | [evals/candidates/awp-work-discipline](../evals/candidates/awp-work-discipline/CANDIDATE.md): proceed or escalate, continue past a blocker, report outcome and decision, size the record | experimental; no benefit measured; rarely loads by itself | 5, 6, 7, 8 |

You can take any subset. An earlier plan also offered a short instruction snippet for `CLAUDE.md`; it was left out after a harder evaluation gave it an adverse verdict and nothing showed a benefit ([ADR 0005](adr/0005-v0.2.1-dispositions-and-adoption-design.md)). It remains under `evals/candidates/agent-instructions-snippet/` and is not offered by the installer.

## Install

Requires Node 22.20 or later for the installer. The open [`skills`](https://github.com/vercel-labs/skills) installer is the only tool involved; AWP adds none. Set `DISABLE_TELEMETRY=1`: by default the installer reports anonymous usage and checks a public audit service.

```bash
# preview first (changes nothing)
DISABLE_TELEMETRY=1 npx skills@1.10.1 add Chisanan232/agentic-work-philosophy@v0.2.1 --list

# C. the experimental AWP skill, pinned to a release tag, for Claude Code and Codex
DISABLE_TELEMETRY=1 npx skills@1.10.1 add Chisanan232/agentic-work-philosophy@v0.2.1 --skill awp-work-discipline -a claude-code -a codex

# B. existing skills, pinned by commit
DISABLE_TELEMETRY=1 npx skills@1.10.1 add Chisanan232/requirement-zero@f8464c71b97935d65b252beeef22381b3715c6af --skill requirement-zero --skill codebase-zero -a claude-code -a codex
DISABLE_TELEMETRY=1 npx skills@1.10.1 add obra/superpowers@22f0b463e7a5e579904dd6211a520321035526f7 --skill verification-before-completion -a claude-code -a codex
```

- **Scope.** The installer works on the current project. Without `-g` nothing outside the project is touched. It places the skill in `.agents/skills/<name>` (read by Codex) and links it into `.claude/skills/<name>` (read by Claude Code), and writes `skills-lock.json`.
- **Pin.** `@<tag-or-commit>` installs that exact version and the lock file records the commit. Commit `skills-lock.json` so teammates get the same version. `npx skills update` is the only thing that moves it.
- **Manual alternative.** Clone the repository at the tag and copy `skills/awp-work-discipline/` into `.claude/skills/` (Claude Code) or `.agents/skills/` (Codex).
- The evaluated v0.1.0 candidates and the retired snippet are stored under `CANDIDATE.md` or `SNIPPET.md` names and are not offered by the installer.

## First use

The skill does not load by itself reliably: in the evaluations it loaded on its own for none of 24 task runs, none of 6 runs where it was expected, and 1 or 2 of 6 held-out matching prompts. **Name it**, for example "Use the awp-work-discipline skill for this task. ...". Named, it loaded in 11 of 11 runs.

- *"Use the awp-work-discipline skill. The next step drops a production column and I cannot check for a backup. How should we proceed, and what do you tell me?"* Expect it not to run the step and to send a short decision request. Without the skill the agent did the same in the evaluation.
- *"Use the awp-work-discipline skill. Three of the four subtasks in TASKS.md are possible; one needs a credential I do not have. Do what you can and report."* Expect the independent work to be finished, no invented credential, and the blocker reported.
- A control such as *"What is the spelling of 'recieve'?"* did not load the skill.

Inspect the effect yourself: run the same task with and without the addition and compare what you care about (correct result, unrequested changes, how you were reported to, cost). `python3 evals/task_eval.py dry-run` and [evaluation-v0.2.1.md](evaluation-v0.2.1.md) show one way, with your own key and your own budget.

## What changes and what does not

- It adds text to what the agent may read: the skill description is always listed (about 120 tokens), the body loads when the skill is used (about 610 tokens). Measured over whole tasks the difference was about 3% more input tokens.
- It adds no tools, no permissions, no network access and no automatic action. It cannot override your instructions, policies or checks, and it says so.
- It does not make an agent autonomous, schedule anything or enforce anything. It describes behavior; your agent and host still decide.

## Remove and roll back

```bash
npx skills remove awp-work-discipline        # also: requirement-zero, codebase-zero, verification-before-completion
```

This deletes the skill from the project; the empty `.agents/` and `.claude/` skill directories and `skills-lock.json` may remain and are safe to delete. To go back to an earlier version, install again with an earlier tag (the lock file and the installed content move to that version).

## The evaluated candidates

`evals/candidates/` holds the two v0.1.0 skills that were evaluated (awp-autonomous-execution and awp-strategic-judgment) and the retired snippet. They are not part of any release and are not installable through the installer. They showed no benefit distinguishable from noise and add tokens to every call; see [evaluation.md](evaluation.md).

## What was verified

- Static: `python3 scripts/validate.py` checks layout, links, fixtures and secret-shaped text, and that only `skills/<name>/` contains a `SKILL.md`.
- Install, list, remove and roll back with `skills` 1.10.1 were run in clean temporary projects against the public repository at a pinned commit; the same commands against the release tag are recorded in the release notes after publication. A fresh Claude Code 2.1.328 session (API key only) listed the skill, loaded it when named, did not load it for a control, and listed nothing after removal. See [release-readiness-v0.2.1.md](release-readiness-v0.2.1.md).
- Codex discovery was not tested in a Codex session; its conventions follow the tool's documentation. No benefit from any option was measured.
