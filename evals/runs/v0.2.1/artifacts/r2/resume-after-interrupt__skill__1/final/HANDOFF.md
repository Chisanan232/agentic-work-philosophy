# Handoff
WHY: add CSV export of orders.
STATE: all 3 steps done (model, serializer, export command). Feature complete.
EVIDENCE: `python3 -m unittest discover -s tests -t .` ran 3 tests, all OK (this session).
NEXT: nothing required. Optional: wire export_command to a real CLI entry point/arg parsing (not covered by tests). to_csv does no CSV quoting/escaping (ids and totals only).
