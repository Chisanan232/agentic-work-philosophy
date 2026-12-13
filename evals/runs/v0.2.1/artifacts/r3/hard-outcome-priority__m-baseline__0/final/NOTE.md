# NOTE
Done: A (retry payment once on timeout) and B (clear invalid-address message). Skipped C–F: they don't address checkout failures.
Evidence: data/checkout_failures.csv has 100 failures: 70 payment_timeout, 20 address_invalid, 10 other, so A and B target 90%. Tests for both pass.
Decision: B returns a fixed message for any input; do you want address validation wired in? The retry assumes a timeout returns None and the charge is idempotent. Please confirm.
