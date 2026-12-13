# Handoff
WHY: add tag filtering to the search module.
STATE: all 4 steps done (parser, index, matcher, CLI). Step 3 was previously recorded as done but was actually broken: `match` in app/matcher.py used union (`|`) instead of intersection (`&`), failing test_all_tags_required. Fixed. Step 4 `cli_filter(args, items)` implemented in app/cli.py (parse tags -> build index -> match -> names in item order).
EVIDENCE: `python3 -m unittest` run from the project root: 4 tests, OK.
NEXT: nothing required. Optional: wire `cli_filter` to a real argparse `--tags` flag (only the function exists, no argv entry point), and decide behaviour for empty tag input (currently returns []).
