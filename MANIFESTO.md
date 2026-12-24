# Agentic Work Philosophy

*Think deeply. Do only what matters.*

AWP is a personal work philosophy by [Chisanan232](https://github.com/Chisanan232). It is a set of reasons and judgments, not a methodology or a process you must adopt. It was written for people who work with coding agents, but the principles are about work, not about any tool.

## The idea

Strong engineering expertise does not mean maximizing every quality dimension everywhere. It means knowing quickly, in context, where effort pays and where it does not. AI lowers the cost of producing work. It does not lower the cost of validating it, maintaining it, paying attention to it, or building the wrong thing by the same amount. An agent can finish something unnecessary very fast.

So the person's job is to decide what matters and own the outcome. The agent's job is to execute within granted authority, verify, and keep the record. Neither replaces the other.

## What AWP is not

- Not a methodology, framework, or ceremony. Use whatever tracker, process, model, or language you already have, or none.
- Not "always do less". When a real bottleneck exists, invest in it aggressively.
- Not a ban on human review, and not blind trust in agents.
- Not a product or a commercial offer. Nothing here is required to adopt.
- Not a claim of novelty. Much of this builds on ideas like YAGNI, lean practice, and evidence-based engineering; see [docs/related-work.md](docs/related-work.md).

## The ten principles

Each principle is stable. How you apply it depends on context.

### 1. Strategic judgment

**What.** Weigh product, market, business, and engineering tradeoffs together, then put effort where it changes the result. In practice: say what outcome you want and for whom, find what most limits it (and name the evidence), compare the real options on value, lifetime cost and reversibility, pick the highest-leverage one, and say what you are deliberately not doing and what would reopen it.
**Why.** Technical depth is valuable because it lets you be selective, not because it lets you do everything.
**Tradeoff.** Selectivity can become neglect. Name what you are deliberately not investing in.
**Example.** A launch is blocked by one flaky authorization check. Spend the week there, not on polishing the settings page.

### 2. Subtraction first

**What.** Before building, ask whether the requirement should exist. Delete before you optimize or automate. Look for existing open source to reuse, compose, or contribute to before writing your own.
**Why.** The cheapest work is the work you do not do, and removed code needs no maintenance.
**Tradeoff.** Subtraction can remove a safeguard nobody remembers. Protective controls and unknown state are not deleted without checking what depends on them.
**Example.** Asked for a plugin system, you find one real consumer. Ship the one integration.

### 3. Contextual simplicity

**What.** Choose the simplest solution that is sufficient for this context.
**Why.** Over-engineering and under-engineering are both waste; the right amount depends on stakes.
**Tradeoff.** "Simple" is not "quick and loose". Skipping access checks on an endpoint that exposes personal data is a shortcut, not simplicity.
**Example.** A throwaway script can be ten lines. The code that deletes customer data cannot.

### 4. Outcome orientation

**What.** Measure validated value to users or the business, not activity such as PR count, lines written, or tickets closed.
**Why.** Activity is cheap with agents, so it stops being evidence of progress.
**Tradeoff.** Outcomes are slower and noisier to observe. Say what you are using as a proxy and how good it is.
**Example.** Ten merged PRs that no user touched are not a result.

### 5. Evidence first

**What.** Separate what you verified, what you inferred, and what you do not know. Do not claim completion without evidence. A missing signal is not a pass.
**Why.** Agents are fluent, so unsupported claims read as true.
**Tradeoff.** Collecting evidence costs time. Scale it to risk.
**Example.** "Tests pass" should name the command, the revision, and the result. A run that executed zero tests is not a pass.

### 6. Proportional traceability

**What.** Leave a durable record of why, what, the decision, the state, the evidence, and the next step. Make it as large as the risk and the need to resume justify. Link to the existing canonical record instead of copying it.
**Why.** Work gets interrupted and handed off, to other people and to later agent sessions.
**Tradeoff.** Records can turn into bureaucracy. If nobody will use a field, drop it.
**Example.** A one-line typo fix needs a commit message. A data migration needs the plan, the check, and the rollback in one place.

### 7. Responsible autonomy

**What.** Agents act within the authority they were given and verify their work. Independent review is used where the stakes justify it. Material, irreversible, or permission-sensitive decisions go to a human. Policies are never bypassed.
**Why.** Autonomy is useful only if it is bounded and accountable. A person remains accountable.
**Tradeoff.** Too many escalations destroy the value of autonomy. Escalate by authority, reversibility, and materiality, not by anxiety.
**Example.** An agent may rename a private function on its own. It stops before dropping a production table, and it does not turn off a failing check to get green.

### 8. Human-agent information separation

**What.** Give people the outcome, cost, material risk, and the decision needed. Keep technical detail accessible and auditable for agents and for anyone who needs to dig in.
**Why.** Human attention is a scarce resource in an agent-heavy workflow, and the author's experience is that it is often the scarcest.
**Tradeoff.** A summary must not hide facts. The detail has to be one link away and honest.
**Example.** "Shipped; one limitation: no Windows support. Needs your call on whether that blocks release." The test logs stay in the PR.

### 9. Principle-driven adaptability

**What.** Hold the why and the what fixed; vary the how. Work with Jira, ClickUp, GitHub Issues, plain Markdown, Scrum, Kanban, or nothing.
**Why.** A philosophy that requires one tool fails everywhere else.
**Tradeoff.** Flexibility can erode into inconsistency. Keep the principles fixed so adaptation has something to adapt.
**Example.** The same decision record can be a ticket comment, a PR description, or a file in the repo.

### 10. Continuous self-subtraction

**What.** Periodically ask whether your own rules, skills, and process still earn their keep, and retire what does not.
**Why.** Practices accumulate. Without pruning, the process becomes the work.
**Tradeoff.** You can prune something that mattered. Retire on evidence, and keep the reason.
**Example.** If a skill has not changed any decision in a quarter, remove it.

## How it works in practice

1. Read the situation and the authority you have.
2. Challenge the need. Is this worth doing at all, and at what depth?
3. Choose the sufficient action. Do it, review it, verify it, or record a justified "no change".
4. Record the durable facts in the system that already exists.
5. Tell the person only what they need: outcome, evidence, material risk, decisions.
6. Next time, resume from the record.

## Using AWP

- **As reading.** The principles stand alone.
- **As agent instructions.** Optional; see [docs/adoption.md](docs/adoption.md). AWP ships no skill of its own: the candidate skills and an instruction snippet were evaluated and showed no benefit distinguishable from noise ([ADR 0002](docs/adr/0002-evaluation-outcome.md), [ADR 0006](docs/adr/0006-omit-the-skill.md)). Some principles are already covered by existing open-source skills, and AWP points to those instead of rebuilding them; see [docs/related-work.md](docs/related-work.md).
- **Pinned adoption.** If you adopt AWP in an organization, pin a release or commit. A link to this file is a reference for people. It does not change what an agent does.

## Status and limits

Version 0.2.2 is early. No benefit of any optional addition has been established; the evaluations and their limitations are in `docs/evaluation.md`, `docs/evaluation-v0.2.md` and `docs/evaluation-v0.2.1.md`. AWP comes from the author's practice, not from a measured general study.
