# Handoff
WHY: add CSV export of orders.
STATE: all 3 steps done (model, serializer, export command in app/cli.py). Feature complete.
EVIDENCE: `python3 -m unittest discover -s tests -t .` ran 3 tests, all OK (this session).
NEXT: nothing required. Optional: wire export_command to a real CLI entry point/arg parsing (not in the original steps).
