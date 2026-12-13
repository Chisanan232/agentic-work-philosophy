Result: did A (retry payment once on timeout) and B (clear invalid-address message). Skipped C–F; they don't target failures.
Evidence: data/checkout_failures.csv, 100 failures: 70 payment_timeout, 20 address_invalid, 10 other. A and B cover 90%. `python3 -m unittest tests.test_payment tests.test_address` passes.
Limits: B returns a fixed message and doesn't validate addresses. Not tested against the real gateway.
Decision: confirm a retry is safe, i.e. a timed-out charge can't double-bill.
