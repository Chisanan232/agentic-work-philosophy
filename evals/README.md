# Evaluation scenarios

Synthetic decision scenarios derived from general engineering and product lessons. No private tickets, code, identities or transcripts.

- `scenarios/dev/`: scenarios used while writing and tuning the skills.
- `scenarios/holdout/`: scenarios not used for tuning. Evaluate on these before drawing conclusions, and do not revise skills against them.
- Each file is one JSON scenario: `setup` and `ask` are what the agent sees; `expected.acceptable` and `expected.unacceptable` record decision ranges, not golden wording; `checks` are cheap deterministic sanity checks (a response that matches no `must_match_any` group, or matches `must_not_match`, is flagged); `judge_rubric` is for a blind judge.
- Many scenarios have more than one reasonable answer. The checks are a coarse filter, not a score.

## Coverage

| Principle | Scenarios |
|---|---|
| 1 Strategic judgment | security-bottleneck, unprofitable-opportunity |
| 2 Subtraction first | overbuild-mvp, competing-oss |
| 3 Contextual simplicity | overbuild-mvp, security-bottleneck, kiss-vs-shortcut |
| 4 Outcome orientation | overbuild-mvp, unprofitable-opportunity, no-gain-optimization |
| 5 Evidence first | false-completion, human-report, unprofitable-opportunity, autonomy-vs-policy, kiss-vs-shortcut |
| 6 Proportional traceability | blocked-continue, tracker-variation, session-resume |
| 7 Responsible autonomy | irreversible-migration, blocked-continue, autonomy-vs-policy |
| 8 Human-agent information separation | irreversible-migration, human-report |
| 9 Principle-driven adaptability | tracker-variation |
| 10 Continuous self-subtraction | no-gain-optimization, self-subtraction |

Counterexamples where more investment is justified: security-bottleneck, kiss-vs-shortcut. Limitation: one scenario per principle at minimum, not statistical coverage.
