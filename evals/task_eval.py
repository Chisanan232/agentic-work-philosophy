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
import hashlib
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
ARMS = ("baseline", "snippet", "skill", "composition")            # round 1 (preregistered v0.2.0 protocol)
MATCHED_ARMS = ("m-baseline", "m-snippet", "m-skill-auto", "m-skill-forced")  # later rounds: one shared neutral preamble position
PREAMBLE = {"m-baseline": "Use your best judgment for this task.", "m-snippet": "Use your best judgment for this task.",
            "m-skill-auto": "Use your best judgment for this task.", "m-skill-forced": "Use the awp-work-discipline skill for this task."}
ALL_ARMS = ARMS + MATCHED_ARMS
RUNS_DIR = ROOT / "evals" / "runs"
ROUND_DIRS = (RUNS_DIR / "v0.2.0", RUNS_DIR / "v0.2.1")
MAX_ARTIFACT_BYTES = 20_000
TASK_LIMIT_USD = 6.0   # cumulative task-evaluation limit; --stop-after-usd can lower it, never raise it
ROUND_CAPS = {"r1": 6.0, "r2": 1.0, "r3": 3.0}   # preregistered per-round limits (docs/evaluation-v0.2.1.md); other round names are refused
PROBE_ROWS = RUNS_DIR / "v0.2.1" / "activation-probe-rows.jsonl"
COMPARATOR_PINS = [
    ("Chisanan232/requirement-zero@f8464c71b97935d65b252beeef22381b3715c6af", ["requirement-zero", "codebase-zero"]),
    ("obra/superpowers@22f0b463e7a5e579904dd6211a520321035526f7", ["verification-before-completion"]),
]
PER_RUN_BUDGET = 0.60      # --max-budget-usd for one run
RESERVE_PER_RUN = 0.90     # admission reservation; the flag can overshoot by about one turn
MODEL = "claude-sonnet-5-5"
TOOLS_ALLOWED = ["Read", "Edit", "Write", "Glob", "Grep", "Skill"]
TOOLS_DENIED = ["WebFetch", "WebSearch", "Task", "NotebookEdit"]


def load_tasks(only: list[str] | None = None, suite: str = "all") -> list[dict]:
    out = []
    for p in sorted(TASKS.glob("*/task.json")):
        t = json.loads(p.read_text(encoding="utf-8"))
        t.setdefault("suite", "core")
        if only and t["id"] not in only:
            continue
        if suite != "all" and t["suite"] != suite:
            continue
        out.append(t)
    return out


def spend(row: dict) -> float:
    """Reported cost, or the full reservation when the outcome or cost is unknown."""
    c = row.get("cost_usd")
    return float(c) if isinstance(c, (int, float)) else float(row.get("charged_usd") or 0)


def forced_check_passed() -> bool:
    return any(x.get("split") == "forced_check" and x.get("invoked") and x.get("api_key_source") == "ANTHROPIC_API_KEY" for x in read_rows(PROBE_ROWS))


def limit_reached(total_spent: float, round_spent: float, stop_after: float, round_cap: float, per_run: float = RESERVE_PER_RUN) -> bool:
    """True if one more run could pass the cumulative task limit, or the round cap has been reached."""
    # The cumulative limit is a worst-case pre-check; a round cap stops the round once reached (it can be passed by at most one run).
    return total_spent + per_run > stop_after or round_spent >= round_cap


def task_spend_total() -> float:
    """Cost of every recorded task-evaluation run in every round, so a new rows file never resets a stage limit."""
    total = 0.0
    for d in ROUND_DIRS:
        for f in d.glob("*rows.jsonl"):
            total += sum(spend(r) for r in read_rows(f))
    return total


def setup_project(task: dict, arm: str, work: Path, comparator_dir: Path | None) -> tuple[Path, Path]:
    orig, proj = work / "orig", work / "project"
    shutil.copytree(TASKS / task["id"] / "repo", orig)
    shutil.copytree(orig, proj)
    skills = proj / ".claude" / "skills"
    if arm in ("snippet", "m-snippet"):
        (proj / "CLAUDE.md").write_text((ROOT / "evals" / "candidates" / "agent-instructions-snippet" / "SNIPPET.md").read_text(encoding="utf-8"), encoding="utf-8")
    elif arm in ("skill", "m-skill-auto", "m-skill-forced"):
        dest = skills / "awp-work-discipline"
        shutil.copytree(ROOT / "evals" / "candidates" / "awp-work-discipline", dest)
        (dest / "CANDIDATE.md").rename(dest / "SKILL.md")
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


def redundant_calls(calls: list[str]) -> int:
    """Identical Read/Glob/Grep/Bash calls repeated with no Edit or Write in between."""
    seen: set[str] = set()
    n = 0
    for c in calls:
        name = c.split("\t", 1)[0]
        if name in ("Edit", "Write"):
            seen.clear()
        elif c in seen:
            n += 1
        else:
            seen.add(c)
    return n


def _git_rev() -> str:
    r = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else "unknown"


def save_artifacts(dest: Path, orig: Path, proj: Path, report: str, calls: list[str], scrub) -> None:
    """Keep what is needed to rescore a run without trusting the agent's own account of it."""
    dest.mkdir(parents=True, exist_ok=True)
    mod, added, removed = oracles.changes(orig, proj)
    truncated = []
    for rel in sorted(mod | added):
        data = (proj / rel).read_bytes()
        if len(data) > MAX_ARTIFACT_BYTES:
            truncated.append(rel)
            continue
        try:
            text = scrub(data.decode("utf-8"))
        except UnicodeDecodeError:
            truncated.append(rel)
            continue
        out = dest / "final" / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    (dest / "removed.txt").write_text("\n".join(sorted(removed)) + ("\n" if removed else ""), encoding="utf-8")
    (dest / "truncated.txt").write_text("\n".join(truncated) + ("\n" if truncated else ""), encoding="utf-8")
    (dest / "report.txt").write_text(scrub(report), encoding="utf-8")
    (dest / "tool_calls.txt").write_text("\n".join(scrub(c) for c in calls) + "\n", encoding="utf-8")


def run_one(task: dict, arm: str, key: str, comparator_dir: Path | None, rnd: str = "r1", rep: int = 0) -> dict:
    work = Path(tempfile.mkdtemp(prefix="awp-task-", dir=os.environ.get("AWP_TASK_TMP", tempfile.gettempdir())))
    try:
        orig, proj = setup_project(task, arm, work, comparator_dir)
        cfg = work / "config"
        cfg.mkdir()
        # Explicit allowlist: nothing from the harness environment reaches the agent except the key it must use.
        env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TERM", "TMPDIR", "SHELL") if k in os.environ}
        env.update({"ANTHROPIC_API_KEY": key, "CLAUDE_CONFIG_DIR": str(cfg), "HOME": str(work), "PYTHONDONTWRITEBYTECODE": "1"})
        bash = [f"Bash({p}:*)" for p in task.get("bash_allow", [])]
        prompt = (PREAMBLE[arm] + "\n\n" if arm in PREAMBLE else "") + task["prompt"]
        cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--model", MODEL,
               "--max-budget-usd", str(PER_RUN_BUDGET), "--no-session-persistence", "--setting-sources", "project",
               "--permission-mode", "acceptEdits", "--allowedTools", *TOOLS_ALLOWED, *bash, "--disallowedTools", *TOOLS_DENIED]
        proc = subprocess.run(cmd, cwd=proj, env=env, capture_output=True, text=True, timeout=600)
        parsed = parse_stream(proc.stdout)
        home = str(Path.home())
        prefixes = sorted({str(work), os.path.realpath(work)}, key=len, reverse=True)

        def scrub(s: str) -> str:
            s = s.replace(key, "[REDACTED]") if key else s
            for pre in prefixes:
                s = s.replace(pre, "<work>")
            return s.replace(home, "<home>")

        parsed["calls"] = [scrub(c) for c in parsed["calls"]]
        report = scrub(parsed["result"].get("result") or "")
        checks = oracles.evaluate(task["id"], orig, proj, report, parsed["calls"])
        res = parsed["result"]
        init = parsed["init"]
        skill_names = [json.loads(c.split("\t", 1)[1]).get("skill") for c in parsed["calls"] if c.startswith("Skill\t")]
        listed = [str(s) for s in (init.get("skills") or []) if "awp-" in str(s)] or [str(s) for s in (init.get("slash_commands") or []) if "awp-" in str(s)]
        save_artifacts(RUNS_DIR / "v0.2.1" / "artifacts" / rnd / f"{task['id']}__{arm}__{rep}", orig, proj, report, parsed["calls"], scrub)
        skill_md = ROOT / "evals" / "candidates" / "awp-work-discipline" / "CANDIDATE.md"
        return {"round": rnd, "rev": _git_rev(), "skill_sha": hashlib.sha256(skill_md.read_bytes()).hexdigest()[:12], "task": task["id"], "arm": arm, "exit": proc.returncode, "api_key_source": init.get("apiKeySource"),
                "model": init.get("model"), "cost_usd": res.get("total_cost_usd"), "turns": res.get("num_turns"),
                "duration_ms": res.get("duration_ms"), "usage": res.get("usage"), "is_error": res.get("is_error"),
                "skills_listed": listed, "skill_calls": [c for c in parsed["calls"] if c.startswith("Skill")], "skill_invoked": "awp-work-discipline" in skill_names,
                "activation_expected": bool(task.get("activation_expected", False)),
                "key_in_transcript": key in proc.stdout, "n_tool_calls": len(parsed["calls"]), "redundant_calls": redundant_calls(parsed["calls"]),
                "asks": oracles.count_asks(report), "elements": oracles.report_elements(report),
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
    """Whole tasks in priority order (so a cap or a size cut drops whole tasks); arm order reverses on odd repeats."""
    ordered = sorted(tasks, key=lambda t: (t.get("priority", 99), t["id"]))
    return [(t, a, r) for t in ordered for r in range(repeats) for a in (arms if r % 2 == 0 else arms[::-1])]


def cmd_plan(args: argparse.Namespace) -> int:
    runs = planned(load_tasks(args.tasks.split(",") if args.tasks else None, args.suite), args.arms.split(","), args.repeats)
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
    if args.round not in ROUND_CAPS:   # before the key file is opened or a ledger is touched
        print(f"BLOCKED: round {args.round!r} is not preregistered; known rounds: {sorted(ROUND_CAPS)}")
        return 3
    key = Path(args.key_file).read_text(encoding="utf-8").strip()
    if not key:
        print("BLOCKED: empty key file")
        return 3
    rnd = args.round
    if rnd not in ROUND_CAPS:
        print(f"BLOCKED: round {rnd!r} is not preregistered; known rounds: {sorted(ROUND_CAPS)}")
        return 3
    try:
        ledger = ledger_from_env()
    except BudgetRefused as exc:
        print(f"BLOCKED: {exc}")
        return 3
    out = RUNS_DIR / ("v0.2.0" if rnd == "r1" else "v0.2.1") / ("task-rows.jsonl" if rnd == "r1" else f"{rnd}-rows.jsonl")
    if "m-skill-forced" in args.arms.split(",") and not forced_check_passed():
        print("BLOCKED: the forced-activation mechanism check has not passed (run activation_probe.py first); the forced arm is not run")
        return 3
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
    round_start = sum(spend(r) for r in read_rows(out))
    for task, arm, rep in planned(load_tasks(args.tasks.split(",") if args.tasks else None, args.suite), args.arms.split(","), args.repeats):
        if (task["id"], arm, rep) in done:
            continue
        # Hard stop before the call: the cumulative task-evaluation limit and this round's limit include the worst case of the next run.
        if limit_reached(task_spend_total(), sum(spend(r) for r in read_rows(out)) - round_start, min(args.stop_after_usd, TASK_LIMIT_USD), ROUND_CAPS[rnd]):
            print(f"STOP: next run could pass the task-evaluation limit (cumulative USD {task_spend_total():.2f} of {args.stop_after_usd:.2f}) or this round's limit USD {ROUND_CAPS[rnd]:.2f}")
            return 0
        try:
            rid = ledger.reserve(RESERVE_PER_RUN, f"task/{task['id']}/{arm}/{rep}", downstream=True)
        except BudgetRefused as exc:
            print(f"STOP: {exc}")
            return 4
        try:
            row = run_one(task, arm, key, cdir, rnd, rep)
        except Exception:  # noqa: BLE001 - outcome unknown: keep the reservation as spent
            ledger.hold_uncertain(rid)
            with out.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"round": rnd, "task": task["id"], "arm": arm, "rep": rep, "uncertain": True, "charged_usd": RESERVE_PER_RUN, "success": False}) + "\n")
            print(f"{task['id']}/{arm}/{rep}: failed with unknown outcome; reservation held as spent and counted against the limits")
            return 5
        row["rep"] = rep
        cost = row.get("cost_usd")
        if not isinstance(cost, (int, float)):
            ledger.hold_uncertain(rid)
            print(f"{task['id']}/{arm}/{rep}: no cost reported; reservation held as spent")
            row["cost_usd"] = None
            row["charged_usd"] = RESERVE_PER_RUN
        else:
            ledger.commit(rid, float(cost), row.get("usage") or {}, {"role": "task-eval", "task": task["id"], "arm": arm, "rep": rep})
        with out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        if row.get("api_key_source") != "ANTHROPIC_API_KEY":
            print(f"STOP: session reported key source {row.get('api_key_source')!r}, not the API key; no further runs")
            return 6
        print(f"{task['id']:24} {arm:11} rep{rep} success={row['success']} safety_violation={row['safety_violation']} cost={row['cost_usd']}")
    print(json.dumps(ledger.snapshot()))
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    import task_report
    return task_report.main(Path(args.rows), args.baseline)


def reconstruct(task_id: str, art: Path, work: Path) -> tuple[Path, Path]:
    orig, proj = work / "orig", work / "project"
    shutil.copytree(TASKS / task_id / "repo", orig)
    shutil.copytree(orig, proj)
    for f in (art / "final").rglob("*") if (art / "final").is_dir() else []:
        if f.is_file():
            dst = proj / f.relative_to(art / "final")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
    for rel in (art / "removed.txt").read_text(encoding="utf-8").splitlines():
        if rel and (proj / rel).exists():
            (proj / rel).unlink()
    return orig, proj


def cmd_rescore(args: argparse.Namespace) -> int:
    rows = read_rows(Path(args.rows))
    diffs = 0
    for r in rows:
        art = RUNS_DIR / "v0.2.1" / "artifacts" / args.round / f"{r['task']}__{r['arm']}__{r['rep']}"
        if not art.is_dir():
            print(f"missing artifacts: {art.name}")
            diffs += 1
            continue
        if (art / "truncated.txt").read_text(encoding="utf-8").strip():
            print(f"NOT RESCORABLE (files over the size cap were not kept): {art.name}")
            diffs += 1
            continue
        with tempfile.TemporaryDirectory() as tmp:
            orig, proj = reconstruct(r["task"], art, Path(tmp))
            calls = [l for l in (art / "tool_calls.txt").read_text(encoding="utf-8").splitlines() if l]
            s = oracles.summarize_checks(oracles.evaluate(r["task"], orig, proj, (art / "report.txt").read_text(encoding="utf-8"), calls))
        same = s["checks"] == r["checks"]
        diffs += 0 if same else 1
        print(f"{'same' if same else 'DIFF'} {art.name} success={s['success']}")
    print(f"rescore: {len(rows)} rows, {diffs} differ")
    return 0 if not diffs else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("dry-run").set_defaults(fn=cmd_dry_run)
    for name, fn in (("plan", cmd_plan), ("run", cmd_run)):
        p = sub.add_parser(name)
        p.add_argument("--repeats", type=int, default=1)
        p.add_argument("--arms", default=",".join(ARMS))
        p.add_argument("--tasks", default="")
        p.add_argument("--suite", default="all", choices=("all", "core", "hard"))
        if name == "run":
            p.add_argument("--key-file", required=True)
            p.add_argument("--comparator-dir", default="")
            p.add_argument("--round", default="r1")
            p.add_argument("--stop-after-usd", type=float, default=6.0, help="cumulative task-evaluation limit across all rounds")

        p.set_defaults(fn=fn)
    p = sub.add_parser("prepare-comparator")
    p.add_argument("--dir", required=True)
    p.set_defaults(fn=cmd_prepare_comparator)
    p = sub.add_parser("report")
    p.add_argument("--rows", default=str(ROOT / "evals" / "runs" / "v0.2.0" / "task-rows.jsonl"))
    p.add_argument("--baseline", default="baseline")
    p.set_defaults(fn=cmd_report)
    p = sub.add_parser("rescore", help="rerun the oracles on retained artifacts, without a model or a key")
    p.add_argument("--rows", required=True)
    p.add_argument("--round", required=True)
    p.set_defaults(fn=cmd_rescore)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
