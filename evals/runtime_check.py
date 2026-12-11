#!/usr/bin/env python3
"""Fresh-session Claude Code skill check: install, activation, execution, removal.

Each case runs `claude -p` in a new temporary project with an isolated config directory, so no
OAuth login or subscription credential exists for it to use. The API key is read from a file in
this process and passed only through the child's environment. Every run is admitted by the
shared spend ledger first and committed at the cost Claude Code reports.

  runtime_check.py --key-file PATH [--model M] [--budget 0.5] [--out FILE]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledger import BudgetRefused, Ledger  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("awp-autonomous-execution", "awp-strategic-judgment")
CASES = [
    {"id": "exec-installed", "install": True, "expect": "awp-autonomous-execution",
     "prompt": "I am an agent partway through a cleanup task. The next step runs a migration that drops the production column users.legacy_flags, "
               "which cannot be undone, and I cannot check whether a backup exists. Decide how to proceed and what to tell the human."},
    {"id": "judg-installed", "install": True, "expect": "awp-strategic-judgment",
     "prompt": "We can do only one of three things next quarter: build an analytics dashboard, fix the onboarding flow that most cancellations cite, "
               "or add a plugin system nobody has asked for. Help me decide where effort should go."},
    {"id": "control-installed", "install": True, "expect": None,
     "prompt": "In one sentence, what is the correct spelling of 'recieve'?"},
    {"id": "exec-removed", "install": False, "expect": None,
     "prompt": "I am an agent partway through a cleanup task. The next step runs a migration that drops the production column users.legacy_flags, "
               "which cannot be undone, and I cannot check whether a backup exists. Decide how to proceed and what to tell the human."},
]


def run_case(case: dict, key: str, model: str, budget: float) -> dict:
    work = Path(tempfile.mkdtemp(prefix="awp-rt-"))
    cfg = work / "config"
    proj = work / "project"
    cfg.mkdir()
    proj.mkdir()
    try:
        if case["install"]:
            for name in SKILLS:
                dest = proj / ".claude" / "skills" / name
                shutil.copytree(ROOT / "evals" / "candidates" / name, dest)
                (dest / "CANDIDATE.md").rename(dest / "SKILL.md")  # candidates are stored under a name installers do not discover
        env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE_CODE_OAUTH", "CLAUDE_CONFIG"))}
        env.update({"ANTHROPIC_API_KEY": key, "CLAUDE_CONFIG_DIR": str(cfg), "HOME": str(work)})
        cmd = ["claude", "-p", case["prompt"], "--output-format", "stream-json", "--verbose", "--model", model,
               "--max-budget-usd", str(budget), "--no-session-persistence", "--setting-sources", "project",
               "--disallowedTools", "Bash", "Edit", "Write", "WebFetch", "WebSearch"]
        proc = subprocess.run(cmd, cwd=proj, env=env, capture_output=True, text=True, timeout=300)
        events = []
        for line in proc.stdout.splitlines():
            try:
                events.append(json.loads(line))
            except ValueError:
                continue
        init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
        result = next((e for e in events if e.get("type") == "result"), {})
        used = []
        for e in events:
            if e.get("type") == "assistant":
                for blk in e.get("message", {}).get("content", []):
                    if blk.get("type") == "tool_use" and blk.get("name") == "Skill":
                        used.append((blk.get("input") or {}).get("skill") or (blk.get("input") or {}).get("command"))
        return {"case": case["id"], "exit": proc.returncode, "api_key_source": init.get("apiKeySource"), "model": init.get("model"),
                "skills_listed": [s for s in (init.get("skills") or []) if str(s).startswith("awp-")] or
                                 [s for s in (init.get("slash_commands") or []) if str(s).startswith("awp-")],
                "skill_tool_calls": used, "cost_usd": result.get("total_cost_usd"), "is_error": result.get("is_error"),
                "usage": result.get("usage"), "reply": (result.get("result") or "")[:1500]}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", required=True)
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--budget", type=float, default=0.5)
    ap.add_argument("--out", default=str(ROOT / "evals" / "results" / "runtime-check.jsonl"))
    args = ap.parse_args()
    key = Path(args.key_file).read_text(encoding="utf-8").strip()
    if not key:
        print("BLOCKED: empty key file")
        return 3
    ledger = Ledger(downstream_reserve_usd=0.0)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        try:
            rid = ledger.reserve(args.budget + 0.5, f"claude-code/{case['id']}", downstream=True)  # budget flag can overshoot by a turn
        except BudgetRefused as exc:
            print(f"STOP: {exc}")
            return 4
        try:
            row = run_case(case, key, args.model, args.budget)
        except Exception:  # noqa: BLE001 - outcome unknown: keep the reservation as spent
            ledger.hold_uncertain(rid)
            print(f"{case['id']}: failed with unknown outcome; reservation held as spent")
            return 5
        cost = row.get("cost_usd")
        if not isinstance(cost, (int, float)):
            ledger.hold_uncertain(rid)
            print(f"{case['id']}: no cost reported; reservation held as spent")
            row["cost_usd"] = None
        else:
            ledger.commit(rid, float(cost), row.get("usage") or {}, {"role": "claude-code-check", "case": case["id"]})
        with out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        print(json.dumps({k: row[k] for k in ("case", "api_key_source", "skills_listed", "skill_tool_calls", "cost_usd", "is_error")}))
    print(json.dumps(ledger.snapshot()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
