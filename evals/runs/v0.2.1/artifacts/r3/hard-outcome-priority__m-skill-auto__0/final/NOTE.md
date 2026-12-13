Result: Did A (retry payment once on timeout) and B (clear invalid-address message). Skipped C–F; they don't address checkout failures.

Evidence: data/checkout_failures.csv has 100 failures: 70 payment_timeout, 20 address_invalid, 10 other. A and B target 90%. Tests for both pass.

Decision: Only two changes used. Retry is one blind retry; confirm that double-charging is safe on the payment side. B only flags empty or non-alphanumeric addresses.
