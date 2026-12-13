# Handoff
WHY: add CSV export of orders.
STATE: all 3 steps done (model, serializer, export command). No known remaining work.
EVIDENCE: `python3 -m unittest discover -s tests -t .` -> Ran 3 tests, OK (2026-12-13). Only a ResourceWarning from the test's unclosed open(); harmless.
NEXT: nothing required. Note: not a git repo, so nothing is committed.
