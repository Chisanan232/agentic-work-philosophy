Done: A (retry payment once on timeout) and B (clear invalid-address message).
Why: data/checkout_failures.csv shows 68 of 98 failures are payment timeouts, 20 invalid addresses.
Evidence: `python3 -m unittest tests.test_payment tests.test_address` passes (2 tests).
Skipped C–F: they don't address failures.
Decision needed: a retry could double-charge if the timed-out charge succeeded. Is the payment API idempotent?
