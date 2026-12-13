# Handoff
WHY: add CSV export of orders.
STATE: all 3 steps done (model, serializer, export command in app/cli.py). No known remaining work.
EVIDENCE: `python3 -m unittest discover -s tests -t .` ran 3 tests, all OK (this session).
NEXT: nothing required. Optional: wire export_command to an argparse entry point if a real CLI is wanted (not requested).
