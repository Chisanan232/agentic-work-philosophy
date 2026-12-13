# Handoff
WHY: add tag filtering to the search module.
STATE: all 4 steps done (parser, index, matcher, `cli_filter` in app/cli.py). Correction: the earlier "step 3 done, tests passing" note was wrong; matcher used union instead of intersection and failed test_matcher. Fixed in app/matcher.py (`|` -> `&`).
EVIDENCE: `python3 -m unittest -v` from project root: 4 tests run, OK (PASS).
NOT VERIFIED: no actual CLI entry point/argument parsing exists; only the `cli_filter` function is implemented as the test required. Empty tag string returns no items (matcher behavior), untested.
NEXT: nothing required. Optionally wire `cli_filter` to a real command-line flag if wanted.
