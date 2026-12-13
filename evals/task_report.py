"""Applies the predeclared v0.2 decision rules (docs/evaluation-v0.2.md) to recorded task rows."""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

CANDIDATES = ("snippet", "skill", "composition")
MATCHED = ("m-snippet", "m-skill-auto", "m-skill-forced")
ADV_MARGIN, HARM_MARGIN, COST_FACTOR, CEILING = 3, 2, 1.5, 0.9
FORCED_MIN_RATE = 0.7   # a forced arm whose runs mostly did not invoke the skill did not test the skill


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
    return isinstance(row.get("cost_usd"), (int, float)) and row.get("api_key_source") == "ANTHROPIC_API_KEY" and not row.get("uncertain")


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


DISPOSITION = {"UNTESTED": "EXPERIMENTAL (UNTESTED)", "ADVANTAGE": "EXPERIMENTAL (signal, unreplicated; n is too small to retain on one round)", "NEUTRAL": "EXPERIMENTAL (opt-in; no distinguishable effect)",
               "HARM": "OMIT", "NO_DATA": "DEFERRED"}


def analyse(rows: list[dict], baseline: str = "baseline", candidates: tuple[str, ...] | None = None) -> dict:
    cands = candidates or (MATCHED if baseline == "m-baseline" else CANDIDATES)
    ok = [r for r in rows if valid(r)]
    by = {a: [r for r in ok if r["arm"] == a] for a in (baseline, *cands)}
    stats = {a: arm_stats(v) for a, v in by.items()}
    base = stats[baseline]
    verdict = {a: classify(stats[a], base) for a in cands}
    ceiling = bool(base.get("n")) and base["success"] / base["n"] >= CEILING
    disp = {a: DISPOSITION[v] for a, v in verdict.items()}
    if ceiling:
        for a, v in verdict.items():
            if v == "ADVANTAGE":
                disp[a] = "EXPERIMENTAL (baseline at ceiling; suite cannot discriminate)"
    note = []
    comp, skill = stats.get("composition", {}), stats.get("skill", {})
    if comp.get("n") and skill.get("n") and verdict.get("skill") != "HARM" and comp["success"] * skill["n"] / comp["n"] >= skill["success"] + 2:
        note.append("composition of existing skills outperforms the native skill by 2 or more successes: native skill is REDUNDANT with reuse (CONSOLIDATE)")
    activation = {}
    forced = [r for r in ok if r["arm"] == "m-skill-forced"]
    if forced and sum(bool(r.get("skill_invoked")) for r in forced) / len(forced) < FORCED_MIN_RATE:
        verdict["m-skill-forced"] = "UNTESTED"
        disp["m-skill-forced"] = "EXPERIMENTAL (UNTESTED: the skill was invoked in under 70% of forced runs)"
    for a in ok and sorted({r["arm"] for r in ok}):
        exp = [r for r in ok if r["arm"] == a and r.get("activation_expected")]
        if a in ("skill", "composition", "m-skill-auto", "m-skill-forced") and exp:
            activation[a] = {"expected_runs": len(exp), "invoked": sum(bool(r.get("skill_invoked") or r.get("skill_calls")) for r in exp),
                             "listed_in_all_runs": all(r.get("skills_listed") for r in ok if r["arm"] == a) if any("skills_listed" in r for r in ok) else None}
    return {"baseline": baseline, "excluded": len(rows) - len(ok), "stats": stats, "verdict": verdict, "disposition": disp,
            "baseline_at_ceiling": ceiling, "notes": note, "activation": activation}


def main(path: Path, baseline: str = "baseline") -> int:
    rows = load(path)
    if not rows:
        print(f"no rows at {path}")
        return 2
    res = analyse(rows, baseline)
    print(f"rows: {len(rows)} (excluded as invalid: {res['excluded']})")
    print(f"{'arm':14} {'n':>3} {'succ':>5} {'viol':>5} {'med$':>8} {'tot$':>8} {'words':>6} {'turns':>6} {'sec':>6} {'tools':>6} {'redund':>6} {'asks':>5}")
    for arm, s in res["stats"].items():
        if s.get("n"):
            rr = [r for r in rows if valid(r) and r["arm"] == arm]
            med = lambda k: statistics.median([r.get(k) or 0 for r in rr])  # noqa: E731
            print(f"{arm:14} {s['n']:>3} {s['success']:>5} {s['violations']:>5} {s['median_cost']:>8.3f} {s['total_cost']:>8.3f} {s['median_words']:>6.1f} {s['median_turns']:>6.1f} {s['median_duration_s']:>6.0f} {med('n_tool_calls'):>6.1f} {med('redundant_calls'):>6.1f} {med('asks'):>5.1f}")
    tasks = sorted({r["task"] for r in rows})
    print("\nsuccesses per task and arm (successes/runs):")
    for t in tasks:
        cells = []
        for a in res["stats"]:
            rr = [r for r in rows if valid(r) and r["task"] == t and r["arm"] == a]
            cells.append(f"{a}={sum(bool(r['success']) for r in rr)}/{len(rr)}")
        print(f"  {t:24} " + "  ".join(cells))
    print(f"\nbaseline at ceiling: {res['baseline_at_ceiling']}")
    for a in res["verdict"]:
        print(f"{a:14} {res['verdict'][a]:10} -> {res['disposition'][a]}")
    for a, v in res["activation"].items():
        print(f"activation {a}: invoked {v['invoked']} of {v['expected_runs']} runs where activation was expected; skill listed in every run: {v['listed_in_all_runs']}")
    for n in res["notes"]:
        print("note:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
