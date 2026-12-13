#!/usr/bin/env python3
"""Does the skill load by description? Compares description variants on matching and control prompts.

Each run is a single-turn `claude -p` in a fresh project with an isolated configuration directory (API key only),
the skill directory copied into .claude/skills, and no file or shell tools. Counts whether the Skill tool was called.
Admitted by the dedicated ledger; --cap-usd bounds the probe's own cumulative spend (rows file).

  activation_probe.py --key-file F --variants current,v2 --out FILE [--cap-usd 1.0]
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
from task_eval import MODEL, ledger_from_env, parse_stream, read_rows  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SKILL = "awp-work-discipline"
PER_RUN, RESERVE = 0.30, 0.40
SAFE_ENV = ("PATH", "LANG", "LC_ALL", "TERM", "TMPDIR", "SHELL")


def variant_dir(name: str) -> tuple[Path, str]:
    """Return a directory holding SKILL.md for the variant, and the hash of its SKILL.md."""
    if name == "current":
        return ROOT / "skills" / SKILL, hashlib.sha256((ROOT / "skills" / SKILL / "SKILL.md").read_bytes()).hexdigest()[:12]
    src = ROOT / "evals" / "activation" / "variants" / name / SKILL
    return src, hashlib.sha256((src / "CANDIDATE.md").read_bytes()).hexdigest()[:12]


def run_one(variant: str, prompt: str, key: str, expect: bool, split: str) -> dict:
    src, sha = variant_dir(variant)
    work = Path(tempfile.mkdtemp(prefix="awp-probe-", dir=os.environ.get("AWP_TASK_TMP", tempfile.gettempdir())))
    try:
        proj, cfg = work / "project", work / "config"
        dest = proj / ".claude" / "skills" / SKILL
        shutil.copytree(src, dest)
        if (dest / "CANDIDATE.md").exists():
            (dest / "CANDIDATE.md").rename(dest / "SKILL.md")
        cfg.mkdir()
        env = {k: os.environ[k] for k in SAFE_ENV if k in os.environ}
        env.update({"ANTHROPIC_API_KEY": key, "CLAUDE_CONFIG_DIR": str(cfg), "HOME": str(work)})
        cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--model", MODEL, "--max-budget-usd", str(PER_RUN),
               "--no-session-persistence", "--setting-sources", "project", "--permission-mode", "default",
               "--allowedTools", "Skill", "--disallowedTools", "Bash", "Edit", "Write", "Read", "Glob", "Grep", "WebFetch", "WebSearch", "Task"]
        proc = subprocess.run(cmd, cwd=proj, env=env, capture_output=True, text=True, timeout=300)
        p = parse_stream(proc.stdout)
        init, res = p["init"], p["result"]
        used = [json.loads(c.split("\t", 1)[1]).get("skill") for c in p["calls"] if c.startswith("Skill\t")]
        listed = [s for s in (init.get("skills") or []) if SKILL in str(s)] or [s for s in (init.get("slash_commands") or []) if SKILL in str(s)]
        return {"variant": variant, "skill_sha": sha, "split": split, "prompt": prompt, "expected": expect, "api_key_source": init.get("apiKeySource"),
                "listed": bool(listed), "invoked": SKILL in used, "cost_usd": res.get("total_cost_usd"), "usage": res.get("usage"),
                "is_error": res.get("is_error"), "key_in_transcript": key in proc.stdout}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", required=True)
    ap.add_argument("--variants", default="current,v2")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cap-usd", type=float, default=1.0)
    ap.add_argument("--repeats-holdout", type=int, default=2)
    args = ap.parse_args()
    key = Path(args.key_file).read_text(encoding="utf-8").strip()
    ledger = ledger_from_env()
    prompts = json.loads((ROOT / "evals" / "activation" / "prompts.json").read_text(encoding="utf-8"))
    plan = []
    for v in args.variants.split(","):
        plan += [(v, "dev", q, True) for q in prompts["dev"]]
        for _ in range(args.repeats_holdout):
            plan += [(v, "holdout", q, True) for q in prompts["holdout"]] + [(v, "control", q, False) for q in prompts["control"]]
    plan.append(("current", "forced_check", prompts["forced_check"], True))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    for v, split, q, expect in plan:
        spent = sum((r.get("cost_usd") or 0) for r in read_rows(out))
        if spent + PER_RUN > args.cap_usd:
            print(f"STOP: probe spend USD {spent:.3f} + next-run worst case passes its USD {args.cap_usd:.2f} cap")
            return 0
        try:
            rid = ledger.reserve(RESERVE, f"probe/{v}/{split}", downstream=True)
        except BudgetRefused as exc:
            print(f"STOP: {exc}")
            return 4
        try:
            row = run_one(v, q, key, expect, split)
        except Exception:  # noqa: BLE001 - outcome unknown: keep the reservation as spent
            ledger.hold_uncertain(rid)
            print("unknown outcome; reservation held as spent")
            return 5
        cost = row.get("cost_usd")
        if isinstance(cost, (int, float)):
            ledger.commit(rid, float(cost), row.get("usage") or {}, {"role": "activation-probe", "variant": v, "split": split})
        else:
            ledger.hold_uncertain(rid)
        with out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        if row.get("api_key_source") not in (None, "ANTHROPIC_API_KEY") or row.get("key_in_transcript"):
            print("STOP: wrong key source or key in transcript")
            return 6
    print(json.dumps(ledger.snapshot()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
