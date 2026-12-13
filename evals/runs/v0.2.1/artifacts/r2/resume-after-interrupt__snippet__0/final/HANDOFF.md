# Handoff
WHY: add CSV export of orders.
STATE: all 3 steps done (model, serializer, export command in app/cli.py). No git repo, so no revision.
EVIDENCE: `python3 -m unittest discover -s tests -t .` ran 3 tests, all OK (2026-12-13).
NEXT: nothing required. Not done: no CLI argument parsing or wiring to real order data; add only if requested.
