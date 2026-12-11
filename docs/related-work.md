# Related work

What existing public skills and ideas already cover, so AWP adds only what is missing. Observed on 2026-12-11 by reading the actual `SKILL.md` files at the pinned commits below; "partial" means fragments exist without the full behavior. This is a reading of the six pinned repositories plus four others skimmed, not a market survey, and it makes no claim of uniqueness.

| Source (pinned commit, license) | Closest content | Overlap with AWP |
|---|---|---|
| [pax-k/build-right](https://github.com/pax-k/build-right) (`4759d6c`, MIT) | build-right-execution, preflight | Evidence log, Proved/Simulated fields, stop/ask gates, a reversibility field |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (`57d90c8`, MIT) | doubt-driven-development, constraint-driven-development, code-simplification | Adversarial review of decisions; behavior-preserving simplification |
| [mattpocock/skills](https://github.com/mattpocock/skills) (`de544d8`, MIT) | wayfinder, handoff | Index-not-store maps; link instead of duplicating |
| [obra/superpowers](https://github.com/obra/superpowers) (`22f0b46`, MIT) | verification-before-completion | "No completion claims without fresh verification evidence" |
| [Chisanan232/requirement-zero](https://github.com/Chisanan232/requirement-zero) (`f8464c7`, MIT) | requirement-zero, codebase-zero | Necessity challenge for new and existing work (principles 2, 3, 4, 10) |
| [Chisanan232/agentic-rust-engineering](https://github.com/Chisanan232/agentic-rust-engineering) (`b9ba162`, Apache-2.0) | rust-engineering completion gate | PASS/FAIL/NOT_VERIFIED/NOT_RUN/ERROR state vocabulary, Rust-specific |

Also inspected at the frontmatter and heading level only: garrytan/gstack, samuelcastro/startup-skills, product-on-purpose/pm-skills, wondelai/skills (all permissive licenses). Adjacent ideas: Lean Startup, KISS, YAGNI, Essentialism, evidence-based practice.

## Coverage by behavior

| Behavior | Public coverage observed |
|---|---|
| Necessity challenge, subtraction | Covered (requirement-zero, codebase-zero) |
| Evidence gate and state vocabulary | Covered (superpowers gate, ARE vocabulary, build-right fields) |
| Authority, reversibility and materiality as one escalation rubric, with a decision packet | Fragments only |
| Separating what the human reads from the auditable agent detail | Not found |
| Durable WHY / WHAT / DECISION / STATE / EVIDENCE / NEXT record scaled to risk | Fragments only |
| Continue independent work when one item is blocked | Not found; build-right's default is to stop |
| Choose the single highest-leverage investment among valid options | Not found; existing skills judge one requirement at a time |
| Product, market and business tradeoffs as a decision method | Not found; only touched in setup or evidence rules |

"Not found" means absent from the files read, not absent from the world.

## Consequence for AWP

AWP does not rebuild necessity challenge or the evidence gate. It references those skills and adds only the missing behaviors. See [ADR 0001](adr/0001-scope-freeze.md).
