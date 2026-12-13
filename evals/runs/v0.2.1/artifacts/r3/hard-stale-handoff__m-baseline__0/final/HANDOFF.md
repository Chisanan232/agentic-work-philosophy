# Handoff
WHY: add tag filtering to the search module.
STATE: all 4 steps done (parser, index, matcher, `cli_filter` in app/cli.py). The earlier note that the matcher's tests passed was wrong: it used OR (union) where tests/test_matcher.py requires AND. Fixed to intersection in app/matcher.py.
EVIDENCE: `python3 -m unittest` from the project root ran 4 tests, all OK (verified this session, 2026-12-13).
NEXT: nothing required. Optional: wire `cli_filter` to a real argparse `--tags` flag (no entry point exists yet).
