# Release readiness: v0.1.0

One state per claim: PASS, FAIL, NOT_RUN, BLOCKED or NOT_VERIFIED. A state is PASS only where the evidence is named; a PASS may carry limits, which are stated in the row. Update this file when a state changes.

Overall: **technical gates only: ready for release, pending the owner's publication authorization.** Rows below that are NOT_VERIFIED or NOT_RUN are listed on purpose and none of them blocks a manifesto-only release. v0.1.0 is the manifesto plus its evidence. The two candidate skills were evaluated and, by the predeclared rule, are not shipped ([ADR 0002](adr/0002-evaluation-outcome.md)). Nothing has been published: the repository is private and has no tag.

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
| Independent review of every merged change | PASS | one exact-head review per pull request; Critical and High findings fixed and re-reviewed |
| Secrets and private data | PASS | validator secret check; reviewers grepped the whole tree for ticket keys, internal URLs and emails; the API key was read only in-process and appears in no file |
| License and attribution | PASS | MIT, copyright holder Chisanan232; related work is linked and pinned, no third-party text copied |
| Profile visuals: personal and Lightning Dust Mite | PASS (limits stated) | headless Chrome, desktop width and a 390px device-emulated width, light and dark captured for both. Inspected by eye: personal desktop light and dark, personal mobile light (the region around the AWP section), studio desktop dark and studio mobile dark. The other captures were taken but not inspected |
| Profile visuals: Horonom | NOT_VERIFIED | its public organization page returns 404 to anonymous visitors; structural checks stand (generated blocks byte-identical, CI-equivalent checks) |
| Canonical AWP link on the three profiles | NOT_RUN | the repository is private; the profiles point to the personal profile anchor until publication |
| Public visibility, tag, release | NOT_RUN | needs the owner's separate publication authorization |

## What publication needs

1. The owner's authorization to make the repository public and tag v0.1.0.
2. After it: confirm the public URL resolves from a clean environment, then replace the interim profile links with the repository link.

## Known limits

The evaluation cannot show whether the skills help in harder or longer tasks, with other models, or with other judges. It shows no effect distinguishable from noise on these 14 scenarios with one agent model and one judge model. v0.1.0 makes no claim of effect.
