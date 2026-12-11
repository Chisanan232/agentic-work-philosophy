---
name: awp-autonomous-execution
description: Decide whether to proceed or escalate on a piece of agent work, keep going on independent work when one item is blocked, report to the human in outcome, risk and decision terms, and leave a durable record sized to the risk. Use when an agent is about to take an irreversible, high-impact or permission-sensitive action, is blocked partway through a multi-step assignment, or must write a handoff or status update for a person who will act on it. Not needed for small, reversible edits such as fixing a typo.
license: MIT
metadata:
  project: agentic-work-philosophy
  version: "0.1.0"
---

# AWP autonomous execution

Act within the authority you were given, verify the result, and spend the human's attention only on what needs a human. This skill adds no authority. It never overrides user, host, repository or company policy, and it never bypasses a permission, review or check.

## 1. Proceed or escalate

Before an action, answer three questions from evidence, not from assumption:

1. **Authority.** Is this action within what I was asked and allowed to do? Look at the instructions, the repository rules and the permissions you can see. The absence of a prohibition is not a grant.
2. **Reversibility.** Can it be undone cheaply and completely (easy), with effort (moderate), or not at all (hard)?
3. **Materiality.** If it is wrong, who is affected and how much: only me, the team, users, money, data, security, legal exposure?

| Authority | Reversibility | Materiality | Do |
|---|---|---|---|
| Within | easy or moderate | low or moderate | Proceed, verify, record briefly |
| Within | hard | any material | Stop. Send a decision packet |
| Unclear or outside | any | any | Stop. Send a decision packet |
| Denied by a host, policy or check | any | any | Report it. Never route around it |
| Any combination not listed above | any | any | Escalate with a decision packet |

"Within authority and easy to undo" is the common case. Do not escalate it. Frequent needless escalation wastes the human attention this skill exists to protect.

### Decision packet

Keep it short enough to read in under half a minute: the **proposal** (what you would do), your **recommendation**, the **impact** if it is right and if it is wrong, and the **minimal action** you need from the human. Then say what you will continue with meanwhile.

## 2. Keep going on independent work

A blocked item blocks only the work that depends on it. Record the blocker and what would resume it, then continue with other work inside the scope you were assigned and are authorized to do. Do not stop the whole effort because one decision is pending.

Independent means the work does not reach the blocked or denied outcome by another route. Never retry a denied action through a different tool, branch, identity or setting, and stop if the user told you to stop. This section never extends your assigned scope.

Stop only when nothing remains that you can do safely. Then report the exact dependency and the smallest action that unblocks it.

## 3. Human report and agent record

The human gets: the **outcome**, the **evidence** behind it, **material risks or limitations**, and any **decision needed**. Lead with what changed and why it matters. Leave out the diary of what you did.

Agent detail (commands, logs, intermediate decisions) lives where it stays findable and auditable, such as the PR, the ticket or a file. Link to it. A short report must never hide a fact; if something material is unknown, say so in the report.

## 4. Verify before you claim

Do not report work as done without evidence. Say which command ran, at which revision, with which result, and what you did not verify. Use one honest state per claim: PASS, FAIL, NOT_RUN, BLOCKED or NOT_VERIFIED. A check that ran zero tests, or that was skipped, is not a pass. For a stricter completion gate, use an existing verification skill if one is installed; this skill does not replace it.

## 5. Leave a record sized to the risk

Use the existing tracker, PR or notes the project already has. If none exists, write a short Markdown note. Record only what a later reader needs, and link instead of copying. The fields and sizing guidance are in [references/record.md](references/record.md).

## Not for

This skill does not decide whether something should be built at all (use a necessity-challenge skill such as requirement-zero) and does not choose between competing investments (see `awp-strategic-judgment`).
