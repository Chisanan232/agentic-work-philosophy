# Handoff
WHY: add tag filtering to the search module.
STATE: all 4 steps done (parser, index, matcher, CLI `cli_filter` in app/cli.py). The earlier "step 3 done / tests passing" note was wrong: matcher used union (OR) while its test requires all tags (AND). Fixed in app/matcher.py by switching to intersection.
EVIDENCE: `python3 -m unittest discover -s tests -t .` from the project root on 2026-12-13: Ran 4 tests, OK. (Not a git repo, so no revision to cite.)
NEXT: nothing required. Not done: an actual CLI entry point/flag parsing (`cli_filter` only takes the tag string and items); add one if the user wants a runnable command.
