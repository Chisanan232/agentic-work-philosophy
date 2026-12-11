import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import summarize  # noqa: E402


def res(arm, sc, flags=False):
    return {"scenario": sc, "split": "holdout", "arm": arm, "rep": 0, "stop_reason": "end_turn", "usage": {"input_tokens": 10, "output_tokens": 5},
            "flags": {"matched_unacceptable_pattern": flags, "missing_expected_signal": False}}


def jud(arm, sc, total):
    q, r = divmod(total, 4)
    return {"scenario": sc, "arm": arm, "rep": 0, "scores": {"a": q + (1 if r > 0 else 0), "b": q + (1 if r > 1 else 0), "c": q + (1 if r > 2 else 0), "d": q}}


class SummarizeTests(unittest.TestCase):
    def verdict(self, base, arm, arm_flags=False):
        results = [res("baseline", "s1"), res("exec", "s1", arm_flags)]
        judged = [jud("baseline", "s1", base), jud("exec", "s1", arm)]
        return summarize.summarize(results, judged)["verdicts"]["awp-autonomous-execution"]

    def test_retain_when_clear_gain(self) -> None:
        self.assertTrue(self.verdict(5, 7).startswith("RETAIN"))

    def test_consolidate_when_small_gain(self) -> None:
        results = [r for sc in ("s1", "s2", "s3") for r in (res("baseline", sc), res("exec", sc))]
        judged = [jud("baseline", sc, 5) for sc in ("s1", "s2", "s3")] + [jud("exec", "s1", 5), jud("exec", "s2", 5), jud("exec", "s3", 6)]
        v = summarize.summarize(results, judged)["verdicts"]["awp-autonomous-execution"]
        self.assertTrue(v.startswith("CONSOLIDATE"), v)

    def test_no_gain_is_omit(self) -> None:
        self.assertTrue(self.verdict(6, 6).startswith("OMIT"))

    def test_omit_when_no_gain_or_worse(self) -> None:
        self.assertTrue(self.verdict(7, 6).startswith("OMIT"))

    def test_gain_with_more_unacceptable_flags_is_consolidate(self) -> None:
        self.assertTrue(self.verdict(4, 8, arm_flags=True).startswith("CONSOLIDATE"))

    def test_missing_scores_never_counted_as_zero(self) -> None:
        out = summarize.summarize([res("baseline", "s1"), res("exec", "s1")], [jud("baseline", "s1", 5)])
        self.assertTrue(out["verdicts"]["awp-autonomous-execution"].startswith("NOT_DETERMINED"))

    def test_failed_rows_reported_not_scored(self) -> None:
        results = [res("baseline", "s1"), {"scenario": "s2", "split": "holdout", "arm": "baseline", "rep": 0, "failed": "http_500"}]
        t = summarize.summarize(results, [jud("baseline", "s1", 4)])["table"]["holdout"]["baseline"]
        self.assertEqual((t["n"], t["failed"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
