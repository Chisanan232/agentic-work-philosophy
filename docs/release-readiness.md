# Release readiness: v0.1.0 candidate

One state per claim: PASS, FAIL, NOT_RUN, BLOCKED or NOT_VERIFIED. A state is PASS only where the evidence is named. Update this file when a state changes.

Overall: **NOT READY for public release.** The content and engineering gates pass. The behavioral evaluation and the runtime activation checks have not run: the credential supplied for them is rejected by the Anthropic API.

| Gate | State | Evidence or reason |
|---|---|---|
| Manifesto covers all ten principles | PASS | `MANIFESTO.md`; independent review of the merged head |
| Skills follow the Agent Skills spec subset | PASS | `scripts/validate.py`; hosted validation job |
| Skills add no authority and defer to policy | PASS | independent adversarial read of both skills, with the findings fixed |
| Static install layout for Claude Code and Codex | PASS | `tests/test_install.py` copies each skill to `.claude/skills` and `.agents/skills` and re-validates |
| Automatic activation in a fresh Claude Code session | NOT_RUN | needs an API-key-billed runtime session; none available |
| Automatic activation in Codex | NOT_RUN | needs a Codex runtime session; not attempted without separate authorization |
| Comparative behavioral evaluation (baseline, each skill alone, both) | BLOCKED | the supplied credential file is not accepted by the API (HTTP 401 on the free auth check; it is not an `sk-ant-` key). Runner, ledger, arms and judge are built and tested with a mocked API. Spend so far: USD 0.00 of the USD 10.00 ceiling |
| Ledger, runner and pricing safeguards | PASS | 48 unit tests; independent review including simulated deleted, empty and corrupt state |
| Pricing confirmed against the live price list | PASS with caveats | read from the official price page; the page lists display names (the mapping to model ids is an assumption), shows no date, and does not say how thinking tokens are billed, so the estimator prices all of `max_tokens` at the output rate |
| Judge scoring | NOT_RUN | blind judge is implemented and tested with a mocked API; it has not run on real replies |
| Independent review of every merged change | PASS | one exact-head review per pull request; Critical and High findings fixed and re-reviewed |
| Secrets and private data | PASS | validator secret check; reviewers grepped the whole tree for ticket keys, internal URLs and emails |
| License and attribution | PASS | MIT, copyright holder Chisanan232; no copied third-party text, related work is linked and pinned |
| Profile visual checks (personal, studio, Horonom) | PARTIAL | rendered in headless Chrome at desktop width: personal profile in light and dark (including the theme-aware map) and studio in dark look correct. Mobile is NOT_VERIFIED (headless sizing clipped the layout). Horonom is NOT_VERIFIED: its public org page returns 404 to anonymous visitors |
| Codex installation | PASS static only | skill layout validates; the installed Codex CLI has no skill-listing command that works without inference, so discovery is not checked |
| Public visibility, tag, release | NOT_RUN | needs the owner's separate publication authorization |

## What would change the overall state

1. A valid Anthropic API key in an isolated file or environment variable, then a run of `evals/run_eval.py` on the dev scenarios and then the holdout scenarios, with the results and limits written into `docs/evaluation.md`.
2. A fresh-session activation check for each tool, using API-key billing for Claude Code.
3. Owner authorization to publish.

If the evaluation shows a skill adds no benefit, remove that skill from the release rather than shipping it.
