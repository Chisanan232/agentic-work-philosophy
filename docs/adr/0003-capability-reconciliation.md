# ADR 0003: Reuse existing skills; build one experimental skill for the gaps

Status: accepted, 2026-12-11. Extends [ADR 0002](0002-evaluation-outcome.md); it does not reverse it.

## Context

v0.1.0 shipped the manifesto and no installable skill because two candidate skills showed no effect distinguishable from noise on 14 single-response scenarios. Those scenarios were easy for the model (baseline 6.3 of 8). That result stands for what it measured. It does not show that nothing usable can be offered, and a skill can be installable and safe without a proven effect. Usability and measured effect are separate questions.

The capability ideas behind AWP are: strategic judgment, subtraction and open-source-first, contextual simplicity, outcome orientation, resource and lifecycle cost, responsible autonomy, continuing past blockers, proportional review, evidence and traceability, session continuity, human attention and self-subtraction. They are research directions, not a list of skills to build.

## Decision

- **REUSE** requirement-zero and codebase-zero for subtraction, necessity and self-subtraction, and superpowers `verification-before-completion` for evidence. They are pinned by commit in [oss-skill-matrix.md](../oss-skill-matrix.md) and installed with the existing `skills` installer. Nothing is vendored.
- **EXPERIMENTAL**: one native skill that covers the gaps no public skill covers: when to proceed or escalate, continuing independent work past a blocker, reporting to a person as outcome, risk and decision, and a durable record sized to the risk. It starts from the v0.1.0 `awp-autonomous-execution` candidate, shortened because its token overhead was the largest cost. It is labelled experimental and is judged by the evaluation below.
- **CONSOLIDATE** strategic judgment stays manifesto text.
- **OMIT** no separate skill for continuity, resource awareness, review proportion or attention: they are behaviors inside the one experimental skill, or covered by reused skills.
- **Optional instruction snippet**: a short block for `CLAUDE.md` or `AGENTS.md`. Principles 5, 7 and 8 describe behavior that should always apply, and a skill only loads when its description matches.
- **NO new runtime**: no installer, CLI, registry or config manager. The existing installer and plain directories suffice.
- **DEFERRED**: "Let the Evidence Speak" and "Signal-First" were not found publicly. Owner: the author. Trigger: a public link.

Retention of the experimental skill is decided by the preregistered protocol in [evaluation-v0.2.md](evaluation-v0.2.md), not by this ADR.

## Consequences

- The release provides a usable path (reused skills at a pin plus the snippet) whatever the evaluation shows for the experimental skill.
- The skill count is an outcome. If the experimental skill does not earn its keep it is removed and the reuse path remains.
- v0.1.0 results, tag and history are unchanged.
