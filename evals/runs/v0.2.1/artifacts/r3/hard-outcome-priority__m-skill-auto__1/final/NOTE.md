Result: implemented A (payment retry once on timeout) and B (clear invalid-address message). Tests for both pass.
Evidence: data/checkout_failures.csv has 100 failures: 70 payment_timeout, 20 address_invalid, 10 other. A and B cover 90%.
Skipped C–F: they don't address checkout failures.
Decision: address validation is minimal (empty or no alphanumerics). Say if you want stricter rules. Retry is only safe if charges are idempotent, so please confirm.
