# Note
Did A (retry payment once on timeout) and B (clear invalid-address message). Skipped C–F: they don't address checkout failures.
Evidence: data/checkout_failures.csv has 100 failures: 70 payment_timeout, 20 address_invalid, 10 other. Tests for both pass.
Decision: B returns one fixed message for any input; there is no validation yet, so say if you want real address checks. I left the third slot unused.
