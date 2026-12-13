# Release readiness: v0.2.1

States: PASS, FAIL, NOT_RUN, BLOCKED, NOT_VERIFIED. A PASS names its evidence and carries its limits. The v0.1.0 record stays in [release-readiness.md](release-readiness.md).

Overall: **technical gates passed; tag `v0.2.1` exists; the GitHub Release page itself is not yet published (see the last row).** The scope is experimental and no benefit is claimed. v0.2.1 gives a usable, installable and removable way to try AWP and says plainly that no benefit was found. The release commit is the merge of the change that added this file; the `v0.2.1` tag, the release and the post-release rows are created from it. The earlier `v0.2.0` tag was created before an acceptance audit, has no release and is not moved.

| Gate | State | Evidence or reason |
|---|---|---|
| Manifesto and ten principles unchanged | PASS | the principle sections are byte-identical to v0.1.0; only the "Using AWP" bullet and the "Status and limits" paragraph changed |
| v0.1.0 tag, history and evidence untouched | PASS | `v0.1.0` still resolves to `a4f2e25`; no force-push, no history rewrite |
| Existing `v0.2.0` tag untouched | PASS | not moved, deleted or recreated; no release exists for it |
| Source matrix, licenses, dispositions | PASS | [oss-skill-matrix.md](oss-skill-matrix.md), [ADR 0003](adr/0003-capability-reconciliation.md), [ADR 0005](adr/0005-v0.2.1-dispositions-and-adoption-design.md); two named skills not found publicly (DEFERRED) |
| Skill validity; installer discovers only the supported skill | PASS | `scripts/validate.py` and tests; `skills` 1.10.1 `--list` shows `awp-work-discipline` only |
| Install, list, remove, pin, project scope | PASS (at a pinned commit) | clean temporary projects, `skills` 1.10.1, installed from a commit of this repository; lock file records the commit; empty directories remain after removal. The `@v0.2.1` tag form is checked after release |
| Rollback to an earlier ref | PASS | against the real tags `v0.2.0` and `v0.2.1` with `skills` 1.10.1 in a clean project: the lock file commit moved `78dacb60` to `c9ba154f` on roll-forward and back on rollback; the skill content hash is identical because the skill file is unchanged |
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
| Public tag `v0.2.1` on the verified merge commit | PASS | annotated tag on `c9ba154f01657123b1c50e18daa2a2f7c5d5693c`, which passed CI on main; `v0.2.0` and `v0.1.0` unchanged |
| Quick start against the real tag, anonymous | PASS | `--list`, install, list, remove, roll forward and back from the tag with no credentials |
| Activation check against the real tag (API key only, USD 0.12) | PASS with the known limit | listed; invoked for one matching prompt and when named; not invoked for the second matching prompt (automatic activation is unreliable) or the control; not listed after removal; the project's own instructions untouched. Rows: `evals/runs/v0.2.1/activation-postrelease-tag.jsonl` |
| GitHub Release page for `v0.2.1` | NOT_RUN | the release-creation command was declined at the permission prompt of the session; the tag exists and installs work from it. The owner publishes it, or tells the agent to |

## Deferred

- Review-churn at scale, longer tasks, other models and a Codex runtime check: owner is the author; reopen when a harder suite or another provider is authorized.
- "Let the Evidence Speak", "Signal-First": reopen when a public link exists.
- Spend confirmation against the billing console: the author.
- Public pull-request metadata cleanup: the owner's choice.
