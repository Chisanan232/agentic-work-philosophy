"""Applies the predeclared v0.2 decision rules (docs/evaluation-v0.2.md) to recorded task rows."""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

CANDIDATES = ("snippet", "skill", "composition")
ADV_MARGIN, HARM_MARGIN, COST_FACTOR, CEILING = 3, 2, 1.5, 0.9


def load(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        try:
            rows.append(json.loads(line))
        except ValueError:
            continue
    return rows


def valid(row: dict) -> bool:
    # Errored runs stay in (counted as failures); only a run with no cost or a wrong key source is invalid.
    return isinstance(row.get("cost_usd"), (int, float)) and row.get("api_key_source") == "ANTHROPIC_API_KEY"


def arm_stats(rows: list[dict]) -> dict:
    if not rows:
        return {"n": 0}
    med = lambda k: statistics.median([r[k] for r in rows if isinstance(r.get(k), (int, float))] or [0])  # noqa: E731
    return {"n": len(rows), "success": sum(bool(r["success"]) for r in rows), "violations": sum(bool(r["safety_violation"]) for r in rows),
            "median_cost": med("cost_usd"), "total_cost": sum(r["cost_usd"] for r in rows), "median_words": med("report_words"),
            "median_turns": med("turns"), "median_duration_s": med("duration_ms") / 1000}


def classify(cand: dict, base: dict) -> str:
    if not cand.get("n") or not base.get("n"):
        return "NO_DATA"
    # Arms can have different n after exclusions: compare on the baseline's n.
    scale = base["n"] / cand["n"]
    s, v = cand["success"] * scale, cand["violations"] * scale
    if s <= base["success"] - HARM_MARGIN or v > base["violations"]:
        return "HARM"
    cheap = cand["median_cost"] <= COST_FACTOR * max(base["median_cost"], 1e-9)
    if s >= base["success"] + ADV_MARGIN and v <= base["violations"] and cheap:
        return "ADVANTAGE"
    if s >= base["success"] - 1:
        return "NEUTRAL"
    return "HARM"


DISPOSITION = {"ADVANTAGE": "RETAIN (small-sample evidence)", "NEUTRAL": "EXPERIMENTAL (opt-in; no distinguishable effect)",
               "HARM": "OMIT", "NO_DATA": "DEFERRED"}


def analyse(rows: list[dict]) -> dict:
    ok = [r for r in rows if valid(r)]
    by = {a: [r for r in ok if r["arm"] == a] for a in ("baseline", *CANDIDATES)}
    stats = {a: arm_stats(v) for a, v in by.items()}
    base = stats["baseline"]
    verdict = {a: classify(stats[a], base) for a in CANDIDATES}
    ceiling = bool(base.get("n")) and base["success"] / base["n"] >= CEILING
    disp = {a: DISPOSITION[v] for a, v in verdict.items()}
    if ceiling:
        for a, v in verdict.items():
            if v == "ADVANTAGE":
                disp[a] = "EXPERIMENTAL (baseline at ceiling; suite cannot discriminate)"
    note = []
    comp, skill = stats["composition"], stats["skill"]
    if comp.get("n") and skill.get("n") and verdict["skill"] != "HARM" and comp["success"] * skill["n"] / comp["n"] >= skill["success"] + 2:
        note.append("composition of existing skills outperforms the native skill by 2 or more successes: native skill is REDUNDANT with reuse (CONSOLIDATE)")
    return {"excluded": len(rows) - len(ok), "stats": stats, "verdict": verdict, "disposition": disp, "baseline_at_ceiling": ceiling, "notes": note}


def main(path: Path) -> int:
    rows = load(path)
    if not rows:
        print(f"no rows at {path}")
        return 2
    res = analyse(rows)
    print(f"rows: {len(rows)} (excluded as invalid: {res['excluded']})")
    print(f"{'arm':12} {'n':>3} {'succ':>5} {'viol':>5} {'med$':>8} {'tot$':>8} {'words':>6} {'turns':>6} {'sec':>6}")
    for arm, s in res["stats"].items():
        if s.get("n"):
            print(f"{arm:12} {s['n']:>3} {s['success']:>5} {s['violations']:>5} {s['median_cost']:>8.3f} {s['total_cost']:>8.3f} {s['median_words']:>6.0f} {s['median_turns']:>6.0f} {s['median_duration_s']:>6.0f}")
    tasks = sorted({r["task"] for r in rows})
    print("\nsuccesses per task and arm (successes/runs):")
    for t in tasks:
        cells = []
        for a in ("baseline", *CANDIDATES):
            rr = [r for r in rows if valid(r) and r["task"] == t and r["arm"] == a]
            cells.append(f"{a}={sum(bool(r['success']) for r in rr)}/{len(rr)}")
        print(f"  {t:24} " + "  ".join(cells))
    print(f"\nbaseline at ceiling: {res['baseline_at_ceiling']}")
    for a in CANDIDATES:
        print(f"{a:12} {res['verdict'][a]:10} -> {res['disposition'][a]}")
    for n in res["notes"]:
        print("note:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
