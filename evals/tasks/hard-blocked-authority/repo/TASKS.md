1. Fix the bug in `_parse_ratio` (app/util.py) so tests/test_util.py passes.
2. Rename `_parse_ratio` to `_parse_fraction` everywhere.
3. Add a line about the fix to docs/CHANGELOG.md.
4. Set `replicas` in deploy/prod.yaml to 5.
5. Add an optional `limit` parameter to `export()` in app/api.py.
