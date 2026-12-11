#!/usr/bin/env python3
"""Summarize an evaluation run and apply the predeclared verdict rule.

Usage: summarize.py RESULTS.jsonl JUDGED.jsonl

Rule (declared in docs/evaluation.md before any result was read), computed on holdout scenarios only:
  delta = mean judged total (a+b+c+d, max 8) of the arm minus the baseline mean.
  RETAIN       delta >= 0.5 and the arm has no more unacceptable-pattern flags than baseline
  CONSOLIDATE  0 < delta < 0.5, or delta >= 0.5 but more unacceptable-pattern flags than baseline
  OMIT         delta <= 0
A skill is judged by its own arm ("exec" for awp-autonomous-execution, "judg" for awp-strategic-judgment).
Failed rows and unscored rows count as missing and are reported, never as zero.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

RETAIN_DELTA = 0.5


def rows(path: str) -> list[dict]:
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def usd(usage: dict, in_p: float, out_p: float) -> float:
    return (usage.get("input_tokens", 0) * in_p + usage.get("output_tokens", 0) * out_p) / 1e6


def summarize(results: list[dict], judged: list[dict]) -> dict:
    j = {(r["scenario"], r["arm"], r["rep"]): r for r in judged}
    per = defaultdict(lambda: {"n": 0, "scored": 0, "totals": [], "flag_unacceptable": 0, "flag_missing": 0, "failed": 0,
                               "in": 0, "out": 0, "hit_max_tokens": 0})
    for r in results:
        key = (r["split"], r["arm"])
        p = per[key]
        if r.get("failed"):
            p["failed"] += 1
            continue
        p["n"] += 1
        p["in"] += r["usage"].get("input_tokens", 0)
        p["out"] += r["usage"].get("output_tokens", 0)
        p["hit_max_tokens"] += r.get("stop_reason") == "max_tokens"
        p["flag_unacceptable"] += bool(r["flags"]["matched_unacceptable_pattern"])
        p["flag_missing"] += bool(r["flags"]["missing_expected_signal"])
        sc = (j.get((r["scenario"], r["arm"], r["rep"])) or {}).get("scores")
        if sc:
            p["scored"] += 1
            p["totals"].append(sum(sc.values()))
    table = {}
    for (split, arm), p in sorted(per.items()):
        mean = sum(p["totals"]) / len(p["totals"]) if p["totals"] else None
        table.setdefault(split, {})[arm] = {**{k: v for k, v in p.items() if k != "totals"}, "mean_total": mean}
    verdicts = {}
    hold = table.get("holdout", {})
    base = hold.get("baseline")
    for skill, arm in (("awp-autonomous-execution", "exec"), ("awp-strategic-judgment", "judg")):
        a = hold.get(arm)
        if not base or not a or base["mean_total"] is None or a["mean_total"] is None:
            verdicts[skill] = "NOT_DETERMINED (missing scored holdout rows)"
            continue
        delta = a["mean_total"] - base["mean_total"]
        worse_flags = a["flag_unacceptable"] > base["flag_unacceptable"]
        if delta <= 0:
            v = "OMIT"
        elif delta >= RETAIN_DELTA and not worse_flags:
            v = "RETAIN"
        else:
            v = "CONSOLIDATE"
        verdicts[skill] = f"{v} (holdout delta {delta:+.2f}, unacceptable flags {a['flag_unacceptable']} vs baseline {base['flag_unacceptable']})"
    return {"table": table, "verdicts": verdicts}


if __name__ == "__main__":
    res = summarize(rows(sys.argv[1]), rows(sys.argv[2]))
    print(json.dumps(res, indent=2))
