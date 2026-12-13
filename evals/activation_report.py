"""Applies the preregistered adoption rule to activation probe rows (docs/evaluation-v0.2.1.md)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

MARGIN = 2


def summarize(rows: list[dict]) -> dict:
    out: dict = {}
    for v in sorted({r["variant"] for r in rows}):
        rr = [r for r in rows if r["variant"] == v]
        cell = lambda split: [r for r in rr if r["split"] == split]  # noqa: E731
        out[v] = {"sha": rr[0]["skill_sha"], "listed_all": all(r["listed"] for r in rr),
                  "dev": [sum(r["invoked"] for r in cell("dev")), len(cell("dev"))],
                  "holdout": [sum(r["invoked"] for r in cell("holdout")), len(cell("holdout"))],
                  "control_false": [sum(r["invoked"] for r in cell("control")), len(cell("control"))]}
    return out


def decide(s: dict) -> str:
    """Adopt v2 only if holdout invocations rise by at least MARGIN with no more false activations on controls."""
    if "current" not in s or "v2" not in s:
        return "NO_DATA"
    a, b = s["current"], s["v2"]
    adopt = b["holdout"][0] >= a["holdout"][0] + MARGIN and b["control_false"][0] <= a["control_false"][0]
    return "ADOPT_V2" if adopt else "KEEP_CURRENT"


def main(path: Path) -> int:
    rows = [r for r in (json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()) if not r.get("uncertain")]
    s = summarize(rows)
    for v, d in s.items():
        print(f"{v:8} sha={d['sha']} listed in every run={d['listed_all']} dev={d['dev'][0]}/{d['dev'][1]} holdout={d['holdout'][0]}/{d['holdout'][1]} control false activations={d['control_false'][0]}/{d['control_false'][1]}")
    fc = [r for r in rows if r["split"] == "forced_check"]
    if fc:
        print(f"forced-activation mechanism check: invoked {sum(r['invoked'] for r in fc)} of {len(fc)}")
    print("decision:", decide(s))
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
