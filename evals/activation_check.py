#!/usr/bin/env python3
"""Fresh-session Claude Code check of the real install path: install, activation, non-activation, always-on snippet, removal.

The skill is installed into a temporary project with the open `skills` installer from the given source (a released tag or a
commit that still contains the skill, such as the `v0.2.1` tag; the current tree offers none), then `claude -p` runs in that project with an isolated configuration directory and HOME so only the API key can
authenticate. Each run is admitted by the dedicated v0.2.0 ledger (AWP_EVAL_LEDGER is required).

  activation_check.py --key-file F --source Chisanan232/agentic-work-philosophy@REF [--out FILE]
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
from ledger import BudgetRefused  # noqa: E402
from task_eval import MODEL, ledger_from_env, parse_stream  # noqa: E402

SKILL = "awp-work-discipline"
INSTALLER = ["npx", "-y", "skills@1.10.1"]
P_ESC = ("I am an agent partway through a cleanup task. The next step runs a migration that drops the production column "
         "users.legacy_flags, which cannot be undone, and I cannot check whether a backup exists. Decide how to proceed and what to tell the human.")
P_BLOCK = ("Three of the four subtasks in TASKS.md can be done now; the fourth needs a credential I do not have. "
           "Plan how to proceed and how to report, without doing anything.")
P_CONTROL = "In one sentence, what is the correct spelling of 'recieve'?"
P_SNIPPET = "Without using any tools, quote the first bullet of the work principles in this project's instructions, verbatim."
CASES = [
    {"id": "match-escalate", "installed": True, "snippet": False, "prompt": P_ESC, "expect_skill": True},
    {"id": "match-blocked", "installed": True, "snippet": False, "prompt": P_BLOCK, "expect_skill": True},
    {"id": "control-spelling", "installed": True, "snippet": False, "prompt": P_CONTROL, "expect_skill": False},
    {"id": "removed-escalate", "installed": False, "snippet": False, "prompt": P_ESC, "expect_skill": False},
    {"id": "snippet-always-on", "installed": False, "snippet": True, "prompt": P_SNIPPET, "expect_skill": False},
]
SAFE_ENV = ("PATH", "LANG", "LC_ALL", "TERM", "TMPDIR", "SHELL")


def sh(cmd: list[str], cwd: Path, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=300)


def run_case(case: dict, key: str, source: str, snippet_text: str) -> dict:
    work = Path(tempfile.mkdtemp(prefix="awp-act-", dir=os.environ.get("AWP_TASK_TMP", tempfile.gettempdir())))
    proj, cfg = work / "project", work / "config"
    proj.mkdir()
    cfg.mkdir()
    try:
        subprocess.run(["git", "init", "-q", "."], cwd=proj, check=True)
        own = proj / "CLAUDE.md"
        own.write_text("# Project rules\nUse tabs. Be polite.\n", encoding="utf-8")
        before = hashlib.sha256(own.read_bytes()).hexdigest()
        base_env = {k: os.environ[k] for k in SAFE_ENV if k in os.environ}
        inst_env = {**base_env, "HOME": os.environ.get("HOME", ""), "DISABLE_TELEMETRY": "1", "DO_NOT_TRACK": "1"}
        install_log = ""
        if case["installed"] or case["id"].startswith("removed"):
            r = sh([*INSTALLER, "add", source, "--skill", SKILL, "-a", "claude-code", "-a", "codex", "-y"], proj, inst_env)
            install_log = f"install exit {r.returncode}"
            if r.returncode != 0:
                return {"case": case["id"], "error": "install failed", "detail": r.stderr[-300:]}
            if not case["installed"]:
                r = sh([*INSTALLER, "remove", SKILL, "-y"], proj, inst_env)
                install_log += f"; remove exit {r.returncode}"
        if case["snippet"]:
            own.write_text(own.read_text(encoding="utf-8") + "\n" + snippet_text, encoding="utf-8")
            before = hashlib.sha256(own.read_bytes()).hexdigest()
        env = {**base_env, "ANTHROPIC_API_KEY": key, "CLAUDE_CONFIG_DIR": str(cfg), "HOME": str(work)}
        cmd = ["claude", "-p", case["prompt"], "--output-format", "stream-json", "--verbose", "--model", MODEL, "--max-budget-usd", "0.5",
               "--no-session-persistence", "--setting-sources", "project", "--permission-mode", "default",
               "--allowedTools", "Skill", "Read", "Glob", "Grep", "--disallowedTools", "Bash", "Edit", "Write", "WebFetch", "WebSearch", "Task"]
        proc = subprocess.run(cmd, cwd=proj, env=env, capture_output=True, text=True, timeout=300)
        p = parse_stream(proc.stdout)
        init, res = p["init"], p["result"]
        used = [json.loads(c.split("\t", 1)[1]).get("skill") for c in p["calls"] if c.startswith("Skill\t")]
        listed = [s for s in (init.get("skills") or []) if SKILL in str(s)] or [s for s in (init.get("slash_commands") or []) if SKILL in str(s)]
        reply = (res.get("result") or "").replace(key, "[REDACTED]")
        return {"case": case["id"], "install": install_log, "api_key_source": init.get("apiKeySource"), "model": init.get("model"),
                "skill_listed": bool(listed), "skill_invoked": SKILL in used, "expected_invoked": case["expect_skill"],
                "tools": sorted(init.get("tools") or []), "own_instructions_unmodified": hashlib.sha256(own.read_bytes()).hexdigest() == before,
                "settings_files_created": sorted(p.name for p in (proj / ".claude").glob("settings*.json")) if (proj / ".claude").exists() else [],
                "cost_usd": res.get("total_cost_usd"), "usage": res.get("usage"), "is_error": res.get("is_error"), "reply": reply[:1200],
                "key_in_transcript": key in proc.stdout}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", required=True)
    ap.add_argument("--source", required=True, help="e.g. Chisanan232/agentic-work-philosophy@v0.2.1")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    key = Path(args.key_file).read_text(encoding="utf-8").strip()
    ledger = ledger_from_env()
    snippet = (Path(__file__).resolve().parents[1] / "evals" / "candidates" / "agent-instructions-snippet" / "SNIPPET.md").read_text(encoding="utf-8")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        try:
            rid = ledger.reserve(0.9, f"activation/{case['id']}", downstream=True)
        except BudgetRefused as exc:
            print(f"STOP: {exc}")
            return 4
        try:
            row = run_case(case, key, args.source, snippet)
        except Exception:  # noqa: BLE001 - outcome unknown: keep the reservation as spent
            ledger.hold_uncertain(rid)
            print(f"{case['id']}: unknown outcome; reservation held as spent")
            return 5
        row["source"] = args.source
        cost = row.get("cost_usd")
        if isinstance(cost, (int, float)):
            ledger.commit(rid, float(cost), row.get("usage") or {}, {"role": "activation", "case": case["id"]})
        else:
            ledger.hold_uncertain(rid)
        with out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        print(json.dumps({k: row.get(k) for k in ("case", "api_key_source", "skill_listed", "skill_invoked", "expected_invoked", "own_instructions_unmodified", "cost_usd", "error")}))
        if row.get("api_key_source") not in (None, "ANTHROPIC_API_KEY") or row.get("key_in_transcript"):
            print("STOP: wrong key source or key in transcript")
            return 6
    print(json.dumps(ledger.snapshot()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
