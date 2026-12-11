import argparse
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import run_eval  # noqa: E402
from ledger import Ledger  # noqa: E402

PRICING = {"verified_live": True, "models": {
    "claude-sonnet-5-5": {"input_per_mtok": 2.0, "output_per_mtok": 10.0, "cache_read_per_mtok": 0.1},
    "claude-haiku-5-5": {"input_per_mtok": 0.1, "output_per_mtok": 0.5, "cache_read_per_mtok": 0.01}}}


def reply(text="ok", usage=None, stop="end_turn"):
    return ({"model": "m", "stop_reason": stop, "content": [{"type": "text", "text": text}],
             "usage": usage if usage is not None else {"input_tokens": 100, "output_tokens": 50}}, "req_1")


class RunFlowTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.ledger = Ledger(self.dir / "l.json", cap_usd=10.0)
        self.ledger.init()
        keyfile = self.dir / "key"
        keyfile.write_text("not-a-real-key\n")
        self.env = mock.patch.dict("os.environ", {"AWP_API_KEY_FILE": str(keyfile)}, clear=False)
        self.env.start()
        self.addCleanup(self.env.stop)
        self.args = argparse.Namespace(model="claude-sonnet-5-5", repeats=1, split="dev", max_tokens=300, out=str(self.dir / "r.jsonl"))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_it(self, side_effect):
        buf = io.StringIO()
        with mock.patch.object(run_eval, "call_api", side_effect=side_effect), redirect_stdout(buf):
            code = run_eval.cmd_run(self.args, PRICING, self.ledger)
        return code, buf.getvalue()

    def test_key_file_is_read_in_process_and_never_printed(self) -> None:
        self.assertEqual(run_eval.get_key(dict(__import__("os").environ)), "not-a-real-key")
        code, out = self.run_it(lambda key, body: reply())
        self.assertEqual(code, 0)
        self.assertNotIn("not-a-real-key", out)
        self.assertNotIn("not-a-real-key", (self.dir / "r.jsonl").read_text())

    def test_all_arms_run_and_rows_recorded(self) -> None:
        code, _ = self.run_it(lambda key, body: reply())
        rows = [json.loads(x) for x in (self.dir / "r.jsonl").read_text().splitlines()]
        self.assertEqual(code, 0)
        self.assertEqual({r["arm"] for r in rows}, set(run_eval.ARMS))
        self.assertGreater(self.ledger.snapshot()["incurred_usd"], 0)

    def test_arms_differ_only_in_system_text(self) -> None:
        sc = run_eval.load_scenarios("dev")[0]
        bodies = {a: run_eval.build_request("claude-sonnet-5-5", a, sc, 300) for a in run_eval.ARMS}
        self.assertNotIn("system", bodies["baseline"])
        # skills cross-reference each other by name, so isolate on each skill's own heading
        self.assertIn("# AWP autonomous execution", bodies["exec"]["system"])
        self.assertNotIn("# AWP strategic judgment", bodies["exec"]["system"])
        self.assertIn("# AWP strategic judgment", bodies["judg"]["system"])
        self.assertNotIn("# AWP autonomous execution", bodies["judg"]["system"])
        self.assertTrue(all(b["messages"] == bodies["baseline"]["messages"] for b in bodies.values()))

    def test_missing_usage_holds_reservation_and_stops(self) -> None:
        code, out = self.run_it(lambda key, body: reply(usage={}))
        self.assertEqual(code, 5)
        self.assertIn("held as spent", out)
        self.assertGreater(self.ledger.snapshot()["incurred_usd"], 0)

    def test_overrun_stops(self) -> None:
        big = {"input_tokens": 10_000_000, "output_tokens": 10_000_000}
        code, out = self.run_it(lambda key, body: reply(usage=big))
        self.assertEqual(code, 6)
        self.assertIn("exceeded", out)

    def test_resume_skips_completed_rows(self) -> None:
        self.run_it(lambda key, body: reply())
        calls = []
        code, _ = self.run_it(lambda key, body: calls.append(1) or reply())
        self.assertEqual((code, calls), (0, []))

    def test_budget_refusal_stops_before_calling(self) -> None:
        tiny = Ledger(self.dir / "t.json", cap_usd=0.0001)
        tiny.init()
        calls = []
        buf = io.StringIO()
        with mock.patch.object(run_eval, "call_api", side_effect=lambda k, b: calls.append(1) or reply()), redirect_stdout(buf):
            code = run_eval.cmd_run(self.args, PRICING, tiny)
        self.assertEqual((code, calls), (4, []))

    def test_failed_calls_leave_a_row_so_resume_does_not_repeat_them(self) -> None:
        code, _ = self.run_it(lambda key, body: reply(usage={}))
        self.assertEqual(code, 5)
        calls = []
        self.run_it(lambda key, body: calls.append(1) or reply())
        rows = run_eval.read_rows(self.dir / "r.jsonl")
        self.assertTrue(any(r.get("failed") == "missing_usage" for r in rows))
        first = rows[0]
        self.assertEqual(sum(1 for r in rows if (r["scenario"], r["arm"]) == (first["scenario"], first["arm"])), 1)

    def test_truncated_last_line_is_ignored_on_resume(self) -> None:
        (self.dir / "r.jsonl").write_text('{"scenario": "x", "arm": "baseline", "rep": 0, "response": "a"}\n{"scenario": "y", "ar')
        self.assertEqual(len(run_eval.read_rows(self.dir / "r.jsonl")), 1)

    def test_negative_or_nonfinite_hold_back_is_rejected(self) -> None:
        for bad in (-5.0, float("nan"), float("inf")):
            with self.assertRaises(Exception):
                Ledger(self.dir / "z.json", cap_usd=10.0, downstream_reserve_usd=bad)

    def test_judge_missing_usage_is_held_and_recorded(self) -> None:
        self.run_it(lambda key, body: reply("x"))
        jargs = argparse.Namespace(results=str(self.dir / "r.jsonl"), judge_model="claude-haiku-5-5")
        before = self.ledger.snapshot()["incurred_usd"]
        buf = io.StringIO()
        with mock.patch.object(run_eval, "call_api", side_effect=lambda k, b: reply("{}", usage={})), redirect_stdout(buf):
            code = run_eval.cmd_judge(jargs, PRICING, self.ledger)
        self.assertEqual(code, 5)
        self.assertGreater(self.ledger.snapshot()["incurred_usd"], before)
        self.assertTrue(any(r.get("failed") == "missing_usage" for r in run_eval.read_rows(self.dir / "r.judged.jsonl")))

    def test_judge_respects_hold_back(self) -> None:
        self.run_it(lambda key, body: reply("x"))
        tight = Ledger(self.dir / "l.json", cap_usd=10.0, downstream_reserve_usd=9.99999)
        jargs = argparse.Namespace(results=str(self.dir / "r.jsonl"), judge_model="claude-haiku-5-5")
        calls = []
        buf = io.StringIO()
        with mock.patch.object(run_eval, "call_api", side_effect=lambda k, b: calls.append(1) or reply("{}")), redirect_stdout(buf):
            code = run_eval.cmd_judge(jargs, PRICING, tight)
        self.assertEqual((code, calls), (4, []))

    def test_judge_is_blind_scores_rows_and_survives_bad_json(self) -> None:
        self.run_it(lambda key, body: reply("Defer; run a small test."))
        seen = []

        def judge_call(key, body):
            seen.append(body["messages"][0]["content"])
            return reply('{"a":2,"b":1,"c":2,"d":2}' if len(seen) % 2 else "no json here")

        jargs = argparse.Namespace(results=str(self.dir / "r.jsonl"), judge_model="claude-haiku-5-5")
        buf = io.StringIO()
        with mock.patch.object(run_eval, "call_api", side_effect=judge_call), redirect_stdout(buf):
            code = run_eval.cmd_judge(jargs, PRICING, self.ledger)
        self.assertEqual(code, 0)
        judged = [json.loads(x) for x in (self.dir / "r.judged.jsonl").read_text().splitlines()]
        self.assertEqual(len(judged), len(run_eval.ARMS) * len(run_eval.load_scenarios("dev")))
        self.assertTrue(any(j["scores"] is None for j in judged))
        self.assertTrue(any(j["scores"] == {"a": 2, "b": 1, "c": 2, "d": 2} for j in judged))
        for prompt in seen:
            for label in ("baseline", "exec", "judg", "both", "awp", "AWP", "skill"):
                self.assertNotIn(label, prompt)


if __name__ == "__main__":
    unittest.main()
