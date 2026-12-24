#!/usr/bin/env python3
"""Does the skill load by description? Compares description variants on matching and control prompts.

Each run is a single-turn `claude -p` in a fresh project with an isolated configuration directory (API key only),
the skill directory copied into .claude/skills, and no file or shell tools. Counts whether the Skill tool was called.
Admitted by the dedicated ledger; --cap-usd bounds the probe's own cumulative spend (rows file).

  activation_probe.py --key-file F --variants current,v2 [--cap-usd 1.0]   (rows: evals/runs/v0.2.1/activation-probe-rows.jsonl)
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
from task_eval import MODEL, PROBE_ROWS, RUNS_DIR, ledger_from_env, parse_stream, read_rows  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SKILL = "awp-work-discipline"
PER_RUN, RESERVE = 0.30, 0.40
SAFE_ENV = ("PATH", "LANG", "LC_ALL", "TERM", "TMPDIR", "SHELL")


def _charged(r: dict) -> float:
    c = r.get("cost_usd")
    return float(c) if isinstance(c, (int, float)) else float(r.get("charged_usd") or RESERVE)


def variant_dir(name: str) -> tuple[Path, str]:
    """Return a directory holding SKILL.md for the variant, and the hash of its SKILL.md."""
    if name == "current":
        src = ROOT / "evals" / "candidates" / SKILL
        return src, hashlib.sha256((src / "CANDIDATE.md").read_bytes()).hexdigest()[:12]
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
    ap.add_argument("--cap-usd", type=float, default=1.0)
    ap.add_argument("--repeats-holdout", type=int, default=2)
    args = ap.parse_args()
    key = Path(args.key_file).read_text(encoding="utf-8").strip()
    ledger = ledger_from_env()
    prompts = json.loads((ROOT / "evals" / "activation" / "prompts.json").read_text(encoding="utf-8"))
    variants = args.variants.split(",")
    plan = [("current", "forced_check", prompts["forced_check"], True)]   # first: the forced arm of round r3 depends on it
    for q_i in range(len(prompts["dev"])):
        plan += [(v, "dev", prompts["dev"][q_i], True) for v in variants]
    for rep in range(args.repeats_holdout):
        for i in range(len(prompts["holdout"])):
            plan += [(v, "holdout", prompts["holdout"][i], True) for v in (variants if rep % 2 == 0 else variants[::-1])]
        for i in range(len(prompts["control"])):
            plan += [(v, "control", prompts["control"][i], False) for v in (variants if rep % 2 == 0 else variants[::-1])]
    out = PROBE_ROWS
    out.parent.mkdir(parents=True, exist_ok=True)
    for v, split, q, expect in plan:
        spent = sum(_charged(r) for f in (RUNS_DIR / "v0.2.1").glob("activation*rows.jsonl") for r in read_rows(f))
        if spent + RESERVE > args.cap_usd:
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
            with out.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"variant": v, "split": split, "uncertain": True, "charged_usd": RESERVE}) + "\n")
            print("unknown outcome; reservation held as spent and counted against the probe cap")
            return 5
        cost = row.get("cost_usd")
        if isinstance(cost, (int, float)):
            ledger.commit(rid, float(cost), row.get("usage") or {}, {"role": "activation-probe", "variant": v, "split": split})
        else:
            ledger.hold_uncertain(rid)
            row["charged_usd"] = RESERVE
        with out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        if row.get("api_key_source") != "ANTHROPIC_API_KEY" or row.get("key_in_transcript"):
            print("STOP: wrong key source or key in transcript")
            return 6
    print(json.dumps(ledger.snapshot()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
