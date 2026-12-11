# Record shape: WHY / WHAT / DECISION / STATE / EVIDENCE / NEXT

A record exists so that someone, or a later agent session, can resume without asking. Write the smallest record that achieves that.

| Field | Answers |
|---|---|
| WHY | The reason this work exists. One line, or a link to where it is already stated. |
| WHAT | What was done or is being done. The outcome, not the keystrokes. |
| DECISION | Choices made that someone might question, with the reason and the alternative rejected. |
| STATE | Where things stand: done, in progress, blocked (on what), or not started. |
| EVIDENCE | What supports the state: command, revision, result, link. What is not verified. |
| NEXT | The next concrete step and who or what takes it. |

## Size it to the risk

| Situation | Record |
|---|---|
| Trivial, reversible (typo, rename) | A clear commit message. No separate record |
| Routine change | PR description: WHAT, EVIDENCE, anything surprising |
| Consequential or hard to reverse (migration, security, data, public release) | All six fields in one place, including the rollback or the reason none exists |
| Work that will be interrupted or handed off | STATE and NEXT must be current before you stop |

## Rules

- **Reuse the existing system.** Jira, ClickUp, GitHub Issues or Projects, a PR, a Markdown file: use what the project already uses. Do not create a new tracker.
- **Link, do not duplicate.** Point at the canonical ticket, PR or document and add only what is new.
- **Be honest about gaps.** Put unknowns and unverified items in EVIDENCE.
- **No private data in public records.** Do not put secrets, private tickets or internal details into public PRs, issues or documents.
- **Drop unused fields.** If no reader needs a field, omit it. Bureaucracy is a failure mode.
