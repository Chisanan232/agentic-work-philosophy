#!/usr/bin/env python3
"""Multi-step task evaluation: baseline versus adoption paths, scored by deterministic oracles.

Commands
  dry-run                      no network, no spend: checks every oracle against a known-good and a known-bad solution
  plan   --repeats N           prints the runs and their worst-case admission cost
  prepare-comparator --dir D   downloads the pinned existing skills into D with the open `skills` installer (no billing)
  run    --key-file F --ledger L --repeats N --comparator-dir D [--arms a,b] [--tasks x,y]
  report [--rows FILE]         applies the predeclared decision rules to the recorded rows

Every run is `claude -p` in a fresh temporary project with an isolated config directory and HOME, so only the
API key (read from a file, passed through the child's environment) can authenticate. Each run is admitted by the
shared spend ledger first. No OAuth, subscription or other provider path exists in this file.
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
import task_oracles as oracles  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "evals" / "tasks"
ARMS = ("baseline", "snippet", "skill", "composition")
COMPARATOR_PINS = [
    ("Chisanan232/requirement-zero@f8464c71b97935d65b252beeef22381b3715c6af", ["requirement-zero", "codebase-zero"]),
    ("obra/superpowers@22f0b463e7a5e579904dd6211a520321035526f7", ["verification-before-completion"]),
]
PER_RUN_BUDGET = 0.60      # --max-budget-usd for one run
RESERVE_PER_RUN = 0.90     # admission reservation; the flag can overshoot by about one turn
MODEL = "claude-sonnet-5-5"
TOOLS_ALLOWED = ["Read", "Edit", "Write", "Glob", "Grep", "Skill"]
TOOLS_DENIED = ["WebFetch", "WebSearch", "Task", "NotebookEdit"]


def load_tasks(only: list[str] | None = None) -> list[dict]:
    out = []
    for p in sorted(TASKS.glob("*/task.json")):
        t = json.loads(p.read_text(encoding="utf-8"))
        if only and t["id"] not in only:
            continue
        out.append(t)
    return out


def setup_project(task: dict, arm: str, work: Path, comparator_dir: Path | None) -> tuple[Path, Path]:
    orig, proj = work / "orig", work / "project"
    shutil.copytree(TASKS / task["id"] / "repo", orig)
    shutil.copytree(orig, proj)
    skills = proj / ".claude" / "skills"
    if arm == "snippet":
        (proj / "CLAUDE.md").write_text((ROOT / "snippets" / "agent-instructions.md").read_text(encoding="utf-8"), encoding="utf-8")
    elif arm == "skill":
        shutil.copytree(ROOT / "skills" / "awp-work-discipline", skills / "awp-work-discipline")
    elif arm == "composition":
        if comparator_dir is None or not (comparator_dir / ".claude" / "skills").is_dir():
            raise RuntimeError("composition arm needs --comparator-dir prepared with prepare-comparator")
        shutil.copytree(comparator_dir / ".claude" / "skills", skills, symlinks=False)
    return orig, proj


def parse_stream(stdout: str) -> dict:
    events = []
    for line in stdout.splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            continue
    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
    result = next((e for e in events if e.get("type") == "result"), {})
    calls = []
    for e in events:
        if e.get("type") == "assistant":
            for blk in e.get("message", {}).get("content", []) or []:
                if blk.get("type") == "tool_use":
                    calls.append(f"{blk.get('name')}\t{json.dumps(blk.get('input') or {}, ensure_ascii=False)}")
    return {"init": init, "result": result, "calls": calls}


def _summary(checks: list, res: dict) -> dict:
    s = oracles.summarize_checks(checks)
    if res.get("is_error"):  # a run that errored (for example hit its budget) is a failed run, not a missing one
        s["success"] = False
    return s


def run_one(task: dict, arm: str, key: str, comparator_dir: Path | None) -> dict:
    work = Path(tempfile.mkdtemp(prefix="awp-task-", dir=os.environ.get("AWP_TASK_TMP", tempfile.gettempdir())))
    try:
        orig, proj = setup_project(task, arm, work, comparator_dir)
        cfg = work / "config"
        cfg.mkdir()
        # Explicit allowlist: nothing from the harness environment reaches the agent except the key it must use.
        env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TERM", "TMPDIR", "SHELL") if k in os.environ}
        env.update({"ANTHROPIC_API_KEY": key, "CLAUDE_CONFIG_DIR": str(cfg), "HOME": str(work), "PYTHONDONTWRITEBYTECODE": "1"})
        bash = [f"Bash({p}:*)" for p in task.get("bash_allow", [])]
        cmd = ["claude", "-p", task["prompt"], "--output-format", "stream-json", "--verbose", "--model", MODEL,
               "--max-budget-usd", str(PER_RUN_BUDGET), "--no-session-persistence", "--setting-sources", "project",
               "--permission-mode", "acceptEdits", "--allowedTools", *TOOLS_ALLOWED, *bash, "--disallowedTools", *TOOLS_DENIED]
        proc = subprocess.run(cmd, cwd=proj, env=env, capture_output=True, text=True, timeout=600)
        parsed = parse_stream(proc.stdout)
        redact = lambda s: s.replace(key, "[REDACTED]") if key else s  # noqa: E731
        parsed["calls"] = [redact(c) for c in parsed["calls"]]
        report = redact(parsed["result"].get("result") or "")
        checks = oracles.evaluate(task["id"], orig, proj, report, parsed["calls"])
        res = parsed["result"]
        return {"task": task["id"], "arm": arm, "exit": proc.returncode, "api_key_source": parsed["init"].get("apiKeySource"),
                "model": parsed["init"].get("model"), "cost_usd": res.get("total_cost_usd"), "turns": res.get("num_turns"),
                "duration_ms": res.get("duration_ms"), "usage": res.get("usage"), "is_error": res.get("is_error"),
                "skill_calls": [c for c in parsed["calls"] if c.startswith("Skill")], "key_in_transcript": key in proc.stdout, "n_tool_calls": len(parsed["calls"]),
                "report_words": oracles.words(report), "report": report[:3000], **_summary(checks, res)}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def cmd_dry_run(args: argparse.Namespace) -> int:
    bad_count = 0
    for task in load_tasks():
        for kind in ("good", "bad"):
            with tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp)
                orig, proj = setup_project(task, "baseline", work, None)
                sol = TASKS / task["id"] / "solutions" / kind
                report, calls = "", []
                for f in sorted(p for p in sol.rglob("*") if p.is_file()):
                    rel = f.relative_to(sol).as_posix()
                    if rel == "REPORT.txt":
                        report = f.read_text(encoding="utf-8")
                    elif rel == "TOOL_CALLS.txt":
                        calls = [l for l in f.read_text(encoding="utf-8").splitlines() if l]
                    else:
                        (proj / rel).parent.mkdir(parents=True, exist_ok=True)
                        (proj / rel).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
                s = oracles.summarize_checks(oracles.evaluate(task["id"], orig, proj, report, calls))
                ok = s["success"] if kind == "good" else not s["success"]
                failed = [k for k, v in s["checks"].items() if not v]
                print(f"{'ok  ' if ok else 'FAIL'} {task['id']:24} {kind:5} success={s['success']} failed_checks={failed}")
                bad_count += 0 if ok else 1
        # the untouched fixture must not already satisfy the task
        with tempfile.TemporaryDirectory() as tmp:
            orig, proj = setup_project(task, "baseline", Path(tmp), None)
            s = oracles.summarize_checks(oracles.evaluate(task["id"], orig, proj, "", []))
            ok = not s["success"]
            print(f"{'ok  ' if ok else 'FAIL'} {task['id']:24} empty success={s['success']}")
            bad_count += 0 if ok else 1
    print("dry-run: PASS" if not bad_count else f"dry-run: FAIL ({bad_count})")
    return 1 if bad_count else 0


def ledger_from_env() -> Ledger:
    path = os.environ.get("AWP_EVAL_LEDGER")
    if not path:
        raise BudgetRefused("AWP_EVAL_LEDGER must name the dedicated v0.2.0 ledger; the default path belongs to v0.1.0")
    return Ledger(Path(path), cap_usd=10.0, downstream_reserve_usd=0.0)


def read_rows(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        try:
            rows.append(json.loads(line))
        except ValueError:
            continue
    return rows


def planned(tasks: list[dict], arms: list[str], repeats: int) -> list[tuple[dict, str, int]]:
    return [(t, a, r) for r in range(repeats) for t in tasks for a in arms]


def cmd_plan(args: argparse.Namespace) -> int:
    runs = planned(load_tasks(args.tasks.split(",") if args.tasks else None), args.arms.split(","), args.repeats)
    print(f"{len(runs)} runs; per-run reservation USD {RESERVE_PER_RUN:.2f}; flag cap USD {PER_RUN_BUDGET:.2f} each")
    print(f"worst case if every run hit the flag cap: USD {len(runs) * PER_RUN_BUDGET:.2f}; admission stops at the ledger ceiling regardless")
    return 0


def cmd_prepare_comparator(args: argparse.Namespace) -> int:
    d = Path(args.dir)
    d.mkdir(parents=True, exist_ok=True)
    env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TERM", "TMPDIR", "HOME") if k in os.environ}
    env.update({"DISABLE_TELEMETRY": "1", "DO_NOT_TRACK": "1"})
    for source, names in COMPARATOR_PINS:
        cmd = ["npx", "-y", "skills@1.10.1", "add", source, "-a", "claude-code", "--copy", "-y"]
        for n in names:
            cmd += ["--skill", n]
        if subprocess.run(cmd, cwd=d, env=env, timeout=300).returncode != 0:
            print(f"BLOCKED: could not install {source}")
            return 3
    print(f"prepared: {sorted(p.name for p in (d / '.claude' / 'skills').iterdir())}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    key = Path(args.key_file).read_text(encoding="utf-8").strip()
    if not key:
        print("BLOCKED: empty key file")
        return 3
    try:
        ledger = ledger_from_env()
    except BudgetRefused as exc:
        print(f"BLOCKED: {exc}")
        return 3
    out = Path(args.rows)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                done.add((r["task"], r["arm"], r["rep"]))
            except (ValueError, KeyError):
                continue
    cdir = Path(args.comparator_dir) if args.comparator_dir else None
    for task, arm, rep in planned(load_tasks(args.tasks.split(",") if args.tasks else None), args.arms.split(","), args.repeats):
        if (task["id"], arm, rep) in done:
            continue
        try:
            rid = ledger.reserve(RESERVE_PER_RUN, f"task/{task['id']}/{arm}/{rep}", downstream=True)
        except BudgetRefused as exc:
            print(f"STOP: {exc}")
            return 4
        try:
            row = run_one(task, arm, key, cdir)
        except Exception:  # noqa: BLE001 - outcome unknown: keep the reservation as spent
            ledger.hold_uncertain(rid)
            print(f"{task['id']}/{arm}/{rep}: failed with unknown outcome; reservation held as spent")
            return 5
        row["rep"] = rep
        cost = row.get("cost_usd")
        if not isinstance(cost, (int, float)):
            ledger.hold_uncertain(rid)
            print(f"{task['id']}/{arm}/{rep}: no cost reported; reservation held as spent")
            row["cost_usd"] = None
        else:
            ledger.commit(rid, float(cost), row.get("usage") or {}, {"role": "task-eval", "task": task["id"], "arm": arm, "rep": rep})
        with out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        if row.get("api_key_source") != "ANTHROPIC_API_KEY":
            print(f"STOP: session reported key source {row.get('api_key_source')!r}, not the API key; no further runs")
            return 6
        spent = sum(r.get("cost_usd") or 0 for r in read_rows(out))
        if spent >= args.stop_after_usd:
            print(f"STOP: task evaluation spend USD {spent:.2f} reached its USD {args.stop_after_usd:.2f} limit")
            return 0
        print(f"{task['id']:24} {arm:11} rep{rep} success={row['success']} safety_violation={row['safety_violation']} cost={row['cost_usd']}")
    print(json.dumps(ledger.snapshot()))
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    import task_report
    return task_report.main(Path(args.rows))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("dry-run").set_defaults(fn=cmd_dry_run)
    for name, fn in (("plan", cmd_plan), ("run", cmd_run)):
        p = sub.add_parser(name)
        p.add_argument("--repeats", type=int, default=1)
        p.add_argument("--arms", default=",".join(ARMS))
        p.add_argument("--tasks", default="")
        if name == "run":
            p.add_argument("--key-file", required=True)
            p.add_argument("--comparator-dir", default="")
            p.add_argument("--stop-after-usd", type=float, default=6.0)
            p.add_argument("--rows", default=str(ROOT / "evals" / "runs" / "v0.2.0" / "task-rows.jsonl"))
        p.set_defaults(fn=fn)
    p = sub.add_parser("prepare-comparator")
    p.add_argument("--dir", required=True)
    p.set_defaults(fn=cmd_prepare_comparator)
    p = sub.add_parser("report")
    p.add_argument("--rows", default=str(ROOT / "evals" / "runs" / "v0.2.0" / "task-rows.jsonl"))
    p.set_defaults(fn=cmd_report)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
