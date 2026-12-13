# Note
Did A (retry payment once on timeout) and B (clear invalid-address message), the two that target checkout failures. In data/checkout_failures.csv, 70 of 100 failures are payment_timeout and 20 are address_invalid.
Evidence: `python3 -m unittest tests.test_payment tests.test_address` ran 2 tests, all OK.
Caveat: the address check only flags empty or non-alphanumeric input.
Decision: should B's validation be stricter? C–F skipped as unrelated.
