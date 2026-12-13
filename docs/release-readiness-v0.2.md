# Release readiness: v0.2.0

States: PASS, FAIL, NOT_RUN, BLOCKED, NOT_VERIFIED. A PASS names its evidence and carries its limits. The v0.1.0 record stays in [release-readiness.md](release-readiness.md).

Overall: **technical gates only: ready for release under the owner's authorization of 2026-12-13.** v0.2.0 gives a usable, installable and removable way to try AWP. It does not claim a measured benefit. The release commit is the merge of the change that added this file; the `v0.2.0` tag, the release and the post-release rows are created from it.

| Gate | State | Evidence or reason |
|---|---|---|
| Manifesto and ten principles unchanged | PASS | the only manifesto edits are the "Using AWP" bullet and the "Status and limits" paragraph; the ten principle sections are byte-identical to v0.1.0 |
| v0.1.0 tag, history and evidence untouched | PASS | `v0.1.0` still resolves to `a4f2e25`; no force-push, no history rewrite |
| Source matrix, licenses, dispositions | PASS | [oss-skill-matrix.md](oss-skill-matrix.md), [ADR 0003](adr/0003-capability-reconciliation.md); two named skills not found publicly (DEFERRED) |
| Skill and snippet validity | PASS | `scripts/validate.py` (spec subset, only `skills/<name>/` holds a `SKILL.md`), unit tests |
| Installer discovers only the supported skill | PASS | `skills` 1.10.1 `--list` on the repository finds `awp-work-discipline` only |
| Install, list, remove, pin, project scope | PASS | clean temporary projects, `skills` 1.10.1, install from a commit; lock file records the commit; empty directories remain after removal |
| Comparative multi-step evaluation | PASS (as run), no effect | [evaluation-v0.2.md](evaluation-v0.2.md): NEUTRAL for snippet, skill and composition; ceiling on the valid tasks |
| Behavioral benefit of skill or snippet | NOT_VERIFIED | no difference shown; not claimed |
| Skill activation reliability | FAIL (limit disclosed) | invoked for 1 of 2 matching prompts in the install check and in 0 of 24 task runs |
| Always-on snippet loads, instructions untouched, no permission change | PASS | fresh Claude Code 2.1.328 session, API key only; tool list identical to control; user `CLAUDE.md` byte-identical |
| Billing path and budget | PASS | every session reported `ANTHROPIC_API_KEY`; key never in a transcript; dedicated ledger, about USD 1.94 estimated of USD 10.00 (stage limit USD 6.00); not confirmed on a billing console |
| Codex runtime | NOT_RUN | no Codex inference was authorized; discovery conventions follow the tool's documentation and were not tested in Codex |
| Independent exact-head review of every merged change | PASS | one or more reviews per pull request; High and Medium findings fixed and re-reviewed |
| Secrets and private data | PASS | validator check, rows scanned; no ticket keys, local paths, session links or credentials in new public content |
| License and attribution | PASS | MIT, unchanged; no third-party text copied, sources referenced by pinned commit |
| Public pull-request metadata | PASS (new work), residual disclosed (v0.1.0 era) | pull requests from this release carry no ticket keys, session links or private paths. Pull requests #1 to #12 from v0.1.0 still carry internal ticket keys, branch names with them and private-session links in their text; this was disclosed at v0.1.0 and was not rewritten: editing a pull request body leaves its public edit history, and deleting merged branches is not needed for any claim here. No content or access follows from them. Owner decision if a cleanup is wanted |
| Profiles (personal, Lightning Dust Mite, Horonom) | PASS | each profile README still links the repository; no profile changed |
| Public tag, release, anonymous access, quick start against the tag | NOT_RUN at this commit | created after merge; results recorded in the release notes |

## Deferred

- Skill description tuning and a harder suite with forced activation: author; reopen on a repeat evaluation.
- Codex runtime check: needs a separately authorized provider.
- "Let the Evidence Speak", "Signal-First": reopen when a public link exists.
- Spend confirmation against the billing console: author.
