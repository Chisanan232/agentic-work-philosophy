# Release readiness: v0.1.0

One state per claim: PASS, FAIL, NOT_RUN, BLOCKED or NOT_VERIFIED. A state is PASS only where the evidence is named; a PASS may carry limits, which are stated in the row. Update this file when a state changes.

Overall: **technical gates only: ready for release, with the owner's authorization given on 2026-12-11.** Rows below that are NOT_VERIFIED or NOT_RUN are listed on purpose and none of them blocks a manifesto-only release. v0.1.0 is the manifesto plus its evidence. The two candidate skills were evaluated and, by the predeclared rule, are not shipped ([ADR 0002](adr/0002-evaluation-outcome.md)). The owner authorized publication on 2026-12-11. The release commit is the merge of the change that added this wording; the `v0.1.0` tag and the GitHub release are created from it and, with the public repository, are the evidence for the rows that depend on them.

| Gate | State | Evidence or reason |
|---|---|---|
| Manifesto covers all ten principles | PASS | `MANIFESTO.md`; independent review of the merged head |
| Comparative evaluation (baseline, each skill alone, both) | PASS | run on 2026-12-11 with API-key billing; results, limits and spend in [evaluation.md](evaluation.md) |
| Per-skill verdict from evidence | PASS | awp-autonomous-execution OMIT, awp-strategic-judgment CONSOLIDATE, by the rule written before any result was read |
| Blind judge | PASS, blinding partial | 88 judged replies; two unparseable judge responses are counted as missing |
| Ledger, runner and pricing safeguards | PASS | 54 unit tests; independent review including simulated deleted, empty and corrupt state; spend USD 1.20 estimated of the USD 10.00 ceiling, no overrun, no uncertain call |
| Pricing and model ids | PASS | live model list confirmed each id's display name; prices read from the official price page, which shows no date and does not say how thinking tokens are billed (the estimator prices all of `max_tokens` at the output rate) |
| Spend confirmed against the billing console | NOT_VERIFIED | figures are estimated from reported token usage; no console report was available |
| Fresh-session Claude Code check of the candidate skills | PASS (one case per skill) | Claude Code 2.1.328, API-key-only auth: listed after install, invoked for matching prompts, not for a control, gone after removal; one case per skill |
| Codex runtime check | NOT_RUN | needs separately authorized billing; no skill is shipped, so no Codex claim is made |
| Candidate skills follow the Agent Skills spec subset | PASS | `scripts/validate.py` checks `evals/candidates/` |
| Experimental skill `skills/awp-work-discipline` | NOT_VERIFIED (effect) | passes `scripts/validate.py` and is the only skill an installer discovers; labelled experimental; its effect on behavior has not been measured, and the evidence for it is tracked in the v0.2.0 evaluation |
| Independent review of every merged change | PASS | one exact-head review per pull request; Critical and High findings fixed and re-reviewed |
| Secrets and private data | PASS | validator secret check; reviewers grepped the whole tree for ticket keys, internal URLs and emails; the API key was read only in-process and appears in no file |
| License and attribution | PASS | MIT, copyright holder Chisanan232; related work is linked and pinned, no third-party text copied |
| Profile visuals: personal and Lightning Dust Mite | PASS (limits stated) | headless Chrome, desktop width and a 390px device-emulated width, light and dark captured for both. Inspected by eye: personal desktop light and dark, personal mobile light (the region around the AWP section), studio desktop dark and studio mobile dark. The other captures were taken but not inspected |
| Profile visuals: Horonom | NOT_VERIFIED | its public organization page returns 404 to anonymous visitors; structural checks stand (generated blocks byte-identical, CI-equivalent checks) |
| Canonical AWP link on the three profiles | NOT_RUN at this commit | to be carried out right after publication through separate reviewed pull requests in the three profile repositories, with the result recorded on the release ticket; the Horonom page cannot be viewed anonymously (see below) |
| Publication-boundary checks before visibility change | PASS | every commit on the default branch and the pull-request branches (71 at the final scan) scanned for key shapes, private-key blocks, tokens, local paths and internal URLs: none found in any file. Commit author metadata uses the address already public in the owner's profile repository, which is intended. Commit messages, branch names and PR titles contain bare internal ticket keys, and commit trailers contain private-session links; no content or access follows from them, and history was not rewritten |
| Public visibility, tag, release | NOT_RUN at this commit | the public repository, the `v0.1.0` tag and the GitHub release are created from this commit after merge; anonymous access is checked right after, with the result recorded on the release ticket |

## Deferred external verification

- Horonom profile visuals and anonymous link check: the organization page returns 404 to anonymous visitors (an account-level GitHub restriction outside this repository). Owner: the repository owner. Reopen when `https://github.com/horonomy` loads anonymously; then render the profile at desktop and 390px widths and check the AWP link.
- Spend against the billing console: estimated only. Owner: the repository owner; check the console usage report for 2026-12-11 whenever convenient.
- Codex runtime check and a harder or larger scenario set: not done and not needed for a manifesto-only release. Reopen if skills are reconsidered.

## Known limits

The evaluation cannot show whether the skills help in harder or longer tasks, with other models, or with other judges. It shows no effect distinguishable from noise on these 14 scenarios with one agent model and one judge model. v0.1.0 makes no claim of effect.
