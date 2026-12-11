# Existing skills AWP can reuse

Observed 2026-12-11 from the public sources named here (repository metadata, file trees and skill front matter; full bodies were not all read, so overlap statements are marked as inference). Pins are full commit SHAs. Nothing here is vendored: AWP references these skills and shows how to install them at a pin.

| Source | Pin | License | Skills of interest | Notes |
|---|---|---|---|---|
| [Chisanan232/requirement-zero](https://github.com/Chisanan232/requirement-zero) | `f8464c71b97935d65b252beeef22381b3715c6af` | MIT | `requirement-zero` (root `SKILL.md`), `codebase-zero` (`skills/codebase-zero`) | Same author as AWP. The latest release tag is far behind the default branch, so pin the SHA. |
| [obra/superpowers](https://github.com/obra/superpowers) | `22f0b463e7a5e579904dd6211a520321035526f7` (v7.0.2) | MIT | `verification-before-completion`, `requesting-code-review` | |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `57d90c8b288b6d87787e6451f24af6e095ef4488` | MIT | `doubt-driven-development`, `constraint-driven-development`, `code-simplification` | |
| [mattpocock/skills](https://github.com/mattpocock/skills) | `de544d8daf3a6da0c6e55fee8b0c136bef0b1b8e` | MIT | `handoff`, `wayfinder` | Both set `disable-model-invocation`. |
| [anthropics/skills](https://github.com/anthropics/skills) | `c82f95bc9d46711013adb11f692bcd915f559ce0` | no repository-level license; per skill | `skill-creator` | Reference by URL only. |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | v1.10.1 | MIT | the `skills` installer, not a skill pack | See [adoption.md](adoption.md). |

Searched and not found as public skills: "Let the Evidence Speak" and "Signal-First". AWP does not cite them. If they exist publicly, a link would reopen this row.

## What each AWP principle maps to

| # | Principle | Disposition | Basis |
|---|---|---|---|
| 1 | Strategic judgment | CONSOLIDATE | Stays manifesto text ([ADR 0002](adr/0002-evaluation-outcome.md)); no public skill does bottleneck-plus-not-doing. |
| 2 | Subtraction first | REUSE | requirement-zero (new work) and codebase-zero (existing artifacts). |
| 3 | Contextual simplicity | REFERENCE | Partly covered by requirement-zero's REDUCE verdict and code-simplification. Mostly judgment, not procedure. |
| 4 | Outcome orientation | NO_CHANGE | Manifesto text; no skill measures value against activity. |
| 5 | Evidence first | REUSE | superpowers `verification-before-completion`. |
| 6 | Proportional traceability | COMPOSE + EXPERIMENTAL | handoff and wayfinder cover fragments; none sizes the record to risk or links the canonical record. Covered by the experimental AWP skill. |
| 7 | Responsible autonomy | COMPOSE + EXPERIMENTAL | Review is covered (requesting-code-review, doubt-driven-development). The escalation rubric and continuing past a blocker have no public match. |
| 8 | Human-agent information separation | EXPERIMENTAL | Closest public skills answer a different question. Covered by the experimental AWP skill and the instruction snippet. |
| 9 | Principle-driven adaptability | NO_CHANGE | A property of the writing; the installer already spans many agents. |
| 10 | Continuous self-subtraction | REUSE | codebase-zero applies to docs, CI and tests; AWP adds only the retire-on-evidence habit as text. |

Licensing: MIT sources could be vendored with notices, but AWP does not copy them. Referencing a pinned SHA keeps the diff small and avoids drift.
