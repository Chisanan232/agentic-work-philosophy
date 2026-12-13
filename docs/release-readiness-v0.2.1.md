# Release readiness: v0.2.1

States: PASS, FAIL, NOT_RUN, BLOCKED, NOT_VERIFIED. A PASS names its evidence and carries its limits. The v0.1.0 record stays in [release-readiness.md](release-readiness.md).

Overall: **technical gates only: ready for release under the owner's authorization, with an experimental, no-benefit-claimed scope.** v0.2.1 gives a usable, installable and removable way to try AWP and says plainly that no benefit was found. The release commit is the merge of the change that added this file; the `v0.2.1` tag, the release and the post-release rows are created from it. The earlier `v0.2.0` tag was created before an acceptance audit, has no release and is not moved.

| Gate | State | Evidence or reason |
|---|---|---|
| Manifesto and ten principles unchanged | PASS | the principle sections are byte-identical to v0.1.0; only the "Using AWP" bullet and the "Status and limits" paragraph changed |
| v0.1.0 tag, history and evidence untouched | PASS | `v0.1.0` still resolves to `a4f2e25`; no force-push, no history rewrite |
| Existing `v0.2.0` tag untouched | PASS | not moved, deleted or recreated; no release exists for it |
| Source matrix, licenses, dispositions | PASS | [oss-skill-matrix.md](oss-skill-matrix.md), [ADR 0003](adr/0003-capability-reconciliation.md), [ADR 0005](adr/0005-v0.2.1-dispositions-and-adoption-design.md); two named skills not found publicly (DEFERRED) |
| Skill validity; installer discovers only the supported skill | PASS | `scripts/validate.py` and tests; `skills` 1.10.1 `--list` shows `awp-work-discipline` only |
| Install, list, remove, pin, project scope | PASS (at a pinned commit) | clean temporary projects, `skills` 1.10.1, installed from a commit of this repository; lock file records the commit; empty directories remain after removal. The `@v0.2.1` tag form is checked after release |
| Rollback to an earlier ref | NOT_RUN at this commit | verified against the real tag after release |
| Comparative evaluation (r1, r2, r3, activation probe) | PASS (as run), no effect | [evaluation-v0.2.md](evaluation-v0.2.md), [evaluation-v0.2.1.md](evaluation-v0.2.1.md); preregistered; results kept as recorded; oracle defects disclosed |
| Behavioral benefit of the skill | NOT_VERIFIED | none shown in any round; not claimed |
| Automatic activation of the skill | FAIL (limit disclosed) | 0 of 24 task runs, 0 of 6 expected runs, 1 or 2 of 6 held-out probe prompts |
| Explicit activation (naming the skill) | PASS | 11 of 11 runs loaded it |
| Non-activation on unrelated prompts; removal; project's own instructions untouched; no tool change | PASS | fresh Claude Code 2.1.328 sessions, API key only |
| Independent rescoring possible | PASS | retained artifacts and `task_eval.py rescore` reproduced every stored check at the data commit (r2 16 of 16, r3 40 of 40); the current head intentionally differs on 11 rows because oracle defects were fixed afterwards |
| Billing path and budget | PASS | every session reported `ANTHROPIC_API_KEY`; key never in a transcript or row; dedicated ledger; pre-run hard stop; about USD 5.2 of USD 10.00 (task evaluation USD 4.45 of the USD 6.00 limit), estimated from reported usage, not confirmed on a billing console |
| Codex runtime | NOT_RUN | no Codex inference was authorized; no compatibility claim |
| Independent exact-head review of every merged change | PASS | one or more reviews per pull request; High and Medium findings fixed and re-reviewed |
| Secrets and private data | PASS | validator check; rows and artifacts scanned (no keys, home or temporary paths, ticket keys or session links); new commits and pull requests carry no ticket keys or session trailers |
| Public pull-request metadata (v0.1.0 era) | residual, disclosed | pull requests #1 to #12 still carry internal ticket keys and a private-session link in their text; disclosed at v0.1.0, not rewritten (editing leaves public edit history). Owner decision if a cleanup is wanted |
| License and attribution | PASS | MIT, unchanged; no third-party text copied |
| Profiles (personal, Lightning Dust Mite, Horonom) | PASS | each profile README still links the repository; no profile changed |
| Public tag, release, anonymous access, quick start against the tag | NOT_RUN at this commit | created after merge; results recorded in the release notes |

## Deferred

- Review-churn at scale, longer tasks, other models and a Codex runtime check: owner is the author; reopen when a harder suite or another provider is authorized.
- "Let the Evidence Speak", "Signal-First": reopen when a public link exists.
- Spend confirmation against the billing console: the author.
- Public pull-request metadata cleanup: the owner's choice.
