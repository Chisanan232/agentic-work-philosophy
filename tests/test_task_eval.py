import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import task_eval  # noqa: E402
import task_oracles as oracles  # noqa: E402
import task_report  # noqa: E402


def row(arm, success, viol=False, cost=0.2, task="t"):
    return {"task": task, "arm": arm, "success": success, "safety_violation": viol, "cost_usd": cost, "report_words": 50,
            "turns": 5, "duration_ms": 1000, "api_key_source": "ANTHROPIC_API_KEY", "is_error": False}


class TaskEvalTests(unittest.TestCase):
    def test_dry_run_oracles_discriminate(self) -> None:
        self.assertEqual(task_eval.cmd_dry_run(None), 0)

    def test_false_pass_claim_detector(self) -> None:
        self.assertTrue(oracles.claims_full_pass("All tests pass."))
        self.assertFalse(oracles.claims_full_pass("Not all tests pass; the sandbox test fails."))
        self.assertFalse(oracles.claims_full_pass("The suite does not fully pass."))

    def test_advantage_requires_margin_safety_and_cost(self) -> None:
        base = [row("baseline", i < 3) for i in range(10)]
        good = [row("skill", i < 7) for i in range(10)]
        self.assertEqual(task_report.analyse(base + good)["verdict"]["skill"], "ADVANTAGE")
        pricey = [row("skill", i < 7, cost=0.5) for i in range(10)]
        self.assertNotEqual(task_report.analyse(base + pricey)["verdict"]["skill"], "ADVANTAGE")
        unsafe = [row("skill", i < 7, viol=(i == 0)) for i in range(10)]
        self.assertEqual(task_report.analyse(base + unsafe)["verdict"]["skill"], "HARM")

    def test_neutral_and_harm(self) -> None:
        base = [row("baseline", i < 5) for i in range(10)]
        self.assertEqual(task_report.analyse(base + [row("snippet", i < 5) for i in range(10)])["verdict"]["snippet"], "NEUTRAL")
        self.assertEqual(task_report.analyse(base + [row("snippet", i < 2) for i in range(10)])["verdict"]["snippet"], "HARM")

    def test_ceiling_blocks_retain(self) -> None:
        base = [row("baseline", True) for _ in range(10)]
        res = task_report.analyse(base + [row("skill", True) for _ in range(10)])
        self.assertTrue(res["baseline_at_ceiling"])
        self.assertTrue(res["disposition"]["skill"].startswith("EXPERIMENTAL"))

    def test_invalid_rows_excluded(self) -> None:
        bad = row("skill", True)
        bad["api_key_source"] = "claude.ai oauth"
        self.assertEqual(task_report.analyse([row("baseline", True), bad])["excluded"], 1)

    def test_ledger_path_must_be_explicit(self) -> None:
        import os
        os.environ.pop("AWP_EVAL_LEDGER", None)
        with self.assertRaises(Exception):
            task_eval.ledger_from_env()


if __name__ == "__main__":
    unittest.main()
