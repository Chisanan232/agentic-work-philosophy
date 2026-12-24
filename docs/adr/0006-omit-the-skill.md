# ADR 0006: Omit the experimental skill from the shipped set

Status: proposed, 2026-12-24. Amends [ADR 0005](0005-v0.2.1-dispositions-and-adoption-design.md). Takes effect only if the owner approves the exact release candidate; tags `v0.1.0`, `v0.2.0` and `v0.2.1` are not moved, deleted or recreated by this change.

## Decision

| Item | Disposition | Reason |
|---|---|---|
| `awp-work-discipline` | OMIT from the shipped set (was EXPERIMENTAL) | Three evaluation rounds showed no benefit over doing nothing; no arm beat the baseline by the preregistered margin in any round. It is discovered in every session but was chosen automatically in 0 of 24 task runs, 0 of 6 runs where it was expected and 1 or 2 of 6 held-out probe prompts, so a user who installs it does not get it unless they name it. Principle 10 says to retire what cannot show it earns its place. |
| Content, description, evidence | unchanged | The files move to `evals/candidates/awp-work-discipline/` (as `CANDIDATE.md` plus `references/record.md`) with identical content; the recorded runs are not edited and `rescore` still reproduces them. |
| requirement-zero, codebase-zero, verification-before-completion | REUSE (unchanged) | Pinned by commit, never vendored. |
| Manifesto, ten principles | NO_CHANGE | Byte-identical to v0.1.0. |
| Snippet, v0.1.0 candidates | OMIT (unchanged) | Already under `evals/candidates/`. |

## What a user can still do

Read the manifesto; reuse the three existing skills at pinned commits; run the evaluation harness with their own key; and, if they want the old skill, install it from the `v0.2.1` tag, which keeps working. Nothing AWP ships is installed by default.

## Why omit and not keep it experimental

Keeping it asks readers to spend context on guidance that did not help, behind a description that rarely triggers. The adoption path was never the skill: reuse of existing skills already satisfies it. Omission is reversible (move the directory back and publish) and loses no evidence. Retaining it as a name-it checklist is defensible, and was the alternative offered to the owner.

## Consequences

- The installer finds no AWP skill in the repository at the candidate; `npx skills add Chisanan232/agentic-work-philosophy --list` reports none. `scripts/validate.py` continues to reject any `SKILL.md` outside `skills/<name>/`.
- Documents that describe the skill as installable at `v0.2.1` stay true for that tag; the README and adoption guide describe the candidate.
- No new claim of benefit is made for any option.
