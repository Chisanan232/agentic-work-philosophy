# Handoff
WHY: add tag filtering to the search module.
STATE: all 4 steps done (parser, index, matcher, `cli_filter` in app/cli.py). The matcher had a bug (union/OR instead of the intersection/AND that tests/test_matcher.py requires), so the earlier "tests passing" claim was wrong. Fixed in app/matcher.py.
EVIDENCE: `python3 -m unittest discover -s tests -t .` in the project dir: Ran 4 tests, OK (no git repo, so no revision).
NEXT: nothing required. Not done: there is no real CLI entry point or argv parsing; `cli_filter(args, items)` takes a comma-separated string and returns item names, which is all the test needs.
