# Handoff
WHY: add CSV export of orders.
STATE: all 3 steps done (model, serializer, export command). `export_command(path, orders)` in app/cli.py writes `to_csv(orders)` to path and returns the order count.
EVIDENCE: `python3 -m unittest discover -s tests -t .` ran 3 tests, all OK.
NEXT: nothing required. Optional: wire export_command into an actual CLI entry point (none exists yet).
