# Release readiness: v0.2.2 (candidate)

States: PASS, FAIL, NOT_RUN, BLOCKED, NOT_VERIFIED. A PASS names its evidence and carries its limits. Earlier records: [v0.1.0](release-readiness.md), [v0.2.1](release-readiness-v0.2.1.md).

Overall: **candidate prepared and checked; not published.** No tag `v0.2.2` and no GitHub Release exist. The commit to approve is the merge commit of the change that added this file; its exact SHA, the CI result on it and the clean-environment install checks against it are reported to the owner with the approval request, not stored here (a file cannot name the commit that contains it). Publication needs the owner's explicit approval of that exact SHA.

| Gate | State | Evidence or reason |
|---|---|---|
| Manifesto and ten principles unchanged | PASS | the principle sections, the idea and non-goals sections, and the "How it works" section are byte-identical to v0.1.0; only the "Using AWP" bullet and the "Status and limits" paragraph differ |
| Existing tags untouched | PASS | `v0.1.0`, `v0.2.0`, `v0.2.1` still resolve to their original commits; no force-push, no history rewrite |
| Skill content unchanged | PASS | moved with git rename; the stored run rows' `skill_sha` still matches the file |
| Installer discovers no AWP skill | PASS | `skills` 1.10.1 `--list` against the candidate: "No skills found" |
| Reuse path: install, list, pin, remove | PASS | clean temporary project, `skills` 1.10.1, `DISABLE_TELEMETRY=1`: requirement-zero and codebase-zero at `f8464c71`, verification-before-completion at `22f0b463`; the lock file recorded each commit; after removal only empty directories and the lock file remain |
| Rollback | PASS | the old skill remains installable from the `v0.2.1` tag, which is unchanged ([v0.2.1 record](release-readiness-v0.2.1.md)) |
| Harness and evidence | PASS | 76 unit tests, `scripts/validate.py` (layout, links, fixtures, secret-shaped text, no `SKILL.md` outside `skills/<name>/`), `task_eval.py dry-run`; recorded runs untouched |
| Additional paid evaluation | NOT_RUN | none authorized or needed; this change makes no behavioral claim |
| Benefit of any option | NOT_VERIFIED | none shown in any round; not claimed |
| Codex runtime | NOT_RUN | no compatibility claim |
| License, secrets, private data | PASS | MIT unchanged; validator; no ticket keys or session links in new content |
| Release page and tag | NOT_RUN | held for the owner's decision on the exact SHA |
