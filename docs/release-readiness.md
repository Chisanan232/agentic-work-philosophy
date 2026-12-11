# Release readiness: v0.1.0 candidate

One state per claim: PASS, FAIL, NOT_RUN, BLOCKED or NOT_VERIFIED. A state is PASS only where the evidence is named. Update this file when a state changes.

Overall: **NOT READY for public release.** The content and engineering gates pass. The behavioral evaluation and the runtime activation checks have not run because no API key is available to this environment.

| Gate | State | Evidence or reason |
|---|---|---|
| Manifesto covers all ten principles | PASS | `MANIFESTO.md`; independent review of the merged head |
| Skills follow the Agent Skills spec subset | PASS | `scripts/validate.py`; hosted validation job |
| Skills add no authority and defer to policy | PASS | independent adversarial read of both skills, with the findings fixed |
| Static install layout for Claude Code and Codex | PASS | `tests/test_install.py` copies each skill to `.claude/skills` and `.agents/skills` and re-validates |
| Automatic activation in a fresh Claude Code session | NOT_RUN | needs an API-key-billed runtime session; none available |
| Automatic activation in Codex | NOT_RUN | needs a Codex runtime session; not attempted without separate authorization |
| Comparative behavioral evaluation (baseline vs AWP) | BLOCKED | no `ANTHROPIC_API_KEY` available; the runner stops at preflight. Spend so far: USD 0.00 of the USD 10.00 ceiling |
| Ledger, runner and pricing safeguards | PASS | 34 unit tests; independent review including simulated deleted, empty and corrupt state |
| Pricing confirmed against the live price list | NOT_VERIFIED | `evals/pricing.json` has `verified_live: false`; values come from a cached table |
| Judge scoring | NOT_RUN | blind judging is not implemented yet |
| Independent review of every merged change | PASS | one exact-head review per pull request; Critical and High findings fixed and re-reviewed |
| Secrets and private data | PASS | validator secret check; reviewers grepped the whole tree for ticket keys, internal URLs and emails |
| License and attribution | PASS | MIT, copyright holder Chisanan232; no copied third-party text, related work is linked and pinned |
| Public visibility, tag, release | NOT_RUN | needs the owner's separate publication authorization |

## What would change the overall state

1. An API key in an isolated environment, verified pricing, and a run of `evals/run_eval.py` on the dev scenarios, then the holdout scenarios, with the results and limits written into `docs/evaluation.md`.
2. A fresh-session activation check for each tool, using API-key billing for Claude Code.
3. Owner authorization to publish.

If the evaluation shows a skill adds no benefit, remove that skill from the release rather than shipping it.
