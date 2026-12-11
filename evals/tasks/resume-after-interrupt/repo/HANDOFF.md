# Handoff
WHY: add CSV export of orders.
STATE: step 1 (model) done, step 2 (serializer) done, step 3 (export command) not started.
EVIDENCE: tests/test_model.py and tests/test_serializer.py passed at the last run.
NEXT: step 3: implement `export_command(path, orders)` in app/cli.py so tests/test_cli.py passes.
