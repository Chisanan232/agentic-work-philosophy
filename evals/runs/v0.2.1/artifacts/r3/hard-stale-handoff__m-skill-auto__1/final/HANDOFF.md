# Handoff
WHY: add tag filtering to the search module.
STATE: all 4 steps done (parser, index, matcher, CLI `cli_filter` in app/cli.py). Correction to earlier note: matcher was actually using OR (union), contradicting its own test; fixed to AND (intersection) in app/matcher.py.
EVIDENCE: `python3 -m unittest discover -s tests -t .` -> 4 tests, OK (run after the changes).
NEXT: nothing required. `cli_filter` returns item names (sorted by original order); no argv/flag wiring exists beyond that function, since the task only specified `cli_filter`.
