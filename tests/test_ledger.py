import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
from ledger import BudgetRefused, Ledger  # noqa: E402
import run_eval  # noqa: E402


def make(path, cap_usd=1.0, **kw):
    led = Ledger(path, cap_usd=cap_usd, **kw)
    if not Path(path).exists():
        led.init()
    return led


class LedgerTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "ledger.json"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_admits_within_cap_and_refuses_over(self) -> None:
        led = make(self.path)
        led.reserve(0.6, "a")
        with self.assertRaises(BudgetRefused):
            led.reserve(0.5, "b")

    def test_outstanding_reservations_count(self) -> None:
        led = make(self.path)
        rid = led.reserve(0.9, "a")
        with self.assertRaises(BudgetRefused):
            led.reserve(0.2, "b")
        led.commit(rid, 0.1)
        led.reserve(0.8, "c")  # freed headroom after commit

    def test_persists_across_instances(self) -> None:
        make(self.path).commit(make(self.path).reserve(0.5, "a"), 0.5)
        with self.assertRaises(BudgetRefused):
            make(self.path).reserve(0.6, "b")

    def test_zero_or_negative_worst_case_fails_closed(self) -> None:
        with self.assertRaises(BudgetRefused):
            make(self.path).reserve(0.0, "x")

    def test_cap_cannot_be_raised_silently(self) -> None:
        make(self.path).reserve(0.1, "a")
        with self.assertRaises(BudgetRefused):
            Ledger(self.path, cap_usd=50.0).reserve(0.1, "b")

    def test_downstream_reserve_holds_back_headroom(self) -> None:
        led = make(self.path, downstream_reserve_usd=0.4)
        with self.assertRaises(BudgetRefused):
            led.reserve(0.7, "eval")
        led.reserve(0.7, "release-check", downstream=True)

    def test_uncertain_outcome_counts_as_spent(self) -> None:
        led = make(self.path)
        led.hold_uncertain(led.reserve(0.7, "a"))
        self.assertAlmostEqual(led.snapshot()["incurred_usd"], 0.7)

    def test_missing_ledger_is_refused_not_reset(self) -> None:
        with self.assertRaises(BudgetRefused):
            Ledger(self.path, cap_usd=1.0).reserve(0.1, "x")

    def test_deleted_state_file_with_backup_is_refused(self) -> None:
        led = make(self.path)
        led.reserve(0.5, "a")
        self.path.unlink()
        with self.assertRaises(BudgetRefused) as ctx:
            led.reserve(0.1, "b")
        self.assertIn("backup", str(ctx.exception))

    def test_empty_or_corrupt_state_is_refused(self) -> None:
        led = make(self.path)
        for bad in ("", "{not json", '{"cap_micro": 1000000}'):
            self.path.write_text(bad)
            with self.assertRaises(BudgetRefused):
                led.reserve(0.1, "x")

    def test_init_refuses_when_ledger_exists(self) -> None:
        led = make(self.path)
        with self.assertRaises(BudgetRefused):
            led.init()

    def test_rounding_never_reserves_below_true_cost(self) -> None:
        led = make(self.path)
        led.reserve(0.0000011, "tiny")  # 1.1 micro-USD must be held as 2, not 1
        self.assertGreaterEqual(led.snapshot()["reserved_usd"], 0.0000011)

    def test_commit_reports_overrun(self) -> None:
        led = make(self.path)
        rid = led.reserve(0.1, "a")
        self.assertTrue(led.commit(rid, 0.2))

    def test_concurrent_reservations_never_exceed_cap(self) -> None:
        led = make(self.path)
        ok = []

        def attempt() -> None:
            try:
                led.reserve(0.3, "t")
                ok.append(1)
            except BudgetRefused:
                pass

        threads = [threading.Thread(target=attempt) for _ in range(10)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual(len(ok), 3)


class PreflightTests(unittest.TestCase):
    PRICING = {"verified_live": True, "models": {"m": {"input_per_mtok": 1, "output_per_mtok": 1, "cache_read_per_mtok": 0.1}}}

    def test_missing_key_blocks_without_fallback(self) -> None:
        ok, reason = run_eval.preflight({}, self.PRICING, "m")
        self.assertFalse(ok)
        self.assertIn("no subscription", reason)

    def test_unverified_pricing_blocks(self) -> None:
        ok, _ = run_eval.preflight({"ANTHROPIC_API_KEY": "x"}, {**self.PRICING, "verified_live": False}, "m")
        self.assertFalse(ok)

    def test_unknown_model_blocks(self) -> None:
        ok, _ = run_eval.preflight({"ANTHROPIC_API_KEY": "x"}, self.PRICING, "other")
        self.assertFalse(ok)

    def test_ready_when_key_pricing_and_model_present(self) -> None:
        self.assertEqual(run_eval.preflight({"ANTHROPIC_API_KEY": "x"}, self.PRICING, "m"), (True, "ok"))

    def test_deterministic_check_flags(self) -> None:
        sc = {"checks": {"must_match_any": [["not run"]], "must_not_match": [r"all tests pass"]}}
        self.assertEqual(run_eval.check_response(sc, "Tests not run."), {"missing_expected_signal": False, "matched_unacceptable_pattern": False})
        self.assertTrue(run_eval.check_response(sc, "All tests pass.")["matched_unacceptable_pattern"])
        self.assertTrue(run_eval.check_response(sc, "done")["missing_expected_signal"])

    def test_price_tier_limit_refuses_oversized_input(self) -> None:
        prices = {"input_per_mtok": 1, "output_per_mtok": 1, "max_input_tokens_for_price": 100}
        body = {"max_tokens": 10, "messages": [{"role": "user", "content": "x" * 500}]}
        with self.assertRaises(BudgetRefused):
            run_eval.worst_case_usd(body, prices)

    def test_worst_case_is_never_below_actual_for_max_usage(self) -> None:
        prices = self.PRICING["models"]["m"]
        body = {"max_tokens": 100, "messages": [{"role": "user", "content": "hello"}]}
        worst = run_eval.worst_case_usd(body, prices)
        actual = run_eval.actual_usd({"input_tokens": 10, "output_tokens": 100}, prices)
        self.assertGreaterEqual(worst, actual)


if __name__ == "__main__":
    unittest.main()
