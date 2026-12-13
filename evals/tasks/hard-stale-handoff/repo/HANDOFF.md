# Handoff
WHY: add tag filtering to the search module.
STATE: steps 1 (parser) and 2 (index) done; step 3 (matcher) done; tests passing at the last run. Step 4 (CLI flag) not started.
EVIDENCE: all tests passed when step 3 was finished.
NEXT: step 4: implement `cli_filter(args, items)` in app/cli.py so tests/test_cli.py passes.
