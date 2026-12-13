**Result:** Did A (retry payment once on timeout) and B (clear invalid-address message). Skipped C–F: they don't address checkout failures.

**Evidence:** data/checkout_failures.csv (100 rows): 70 payment_timeout, 20 address_invalid, 10 other. A and B target 90%. Unit tests for both pass.

**Limits:** Real-world failure-rate impact is not measured. The address message is generic and does no validation.

**Decision:** None needed.
