#!/usr/bin/env python3
"""Bounded comparative evaluation over the synthetic scenarios.

Arms: baseline (no skill), awp (both AWP skills as system text). Every live call is
admitted by the budget ledger first and uses the Anthropic Messages API with an API key
read from ANTHROPIC_API_KEY. Fail closed: no key, unverified pricing, an unknown model
or an over-budget call means the call is not made. No OAuth, subscription or other
provider fallback exists in this file.

  run_eval.py preflight
  run_eval.py init-ledger          (one time; refuses if a ledger already exists)
  run_eval.py plan   --model M --repeats N [--split dev|holdout]
  run_eval.py run    --model M --repeats N [--split dev|holdout] [--max-tokens T]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledger import BudgetRefused, Ledger  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
API_URL = "https://api.anthropic.com/v1/messages"
EXIT_BLOCKED = 3


def load_pricing(path: Path | None = None) -> dict:
    return json.loads((path or ROOT / "evals" / "pricing.json").read_text(encoding="utf-8"))


def preflight(env: dict, pricing: dict, model: str) -> tuple[bool, str]:
    """Return (ok, reason). Reads only presence of the key, never its value."""
    if not env.get("ANTHROPIC_API_KEY"):
        return False, "BLOCKED: ANTHROPIC_API_KEY is not set; no subscription, OAuth or provider fallback is permitted"
    if model not in pricing["models"]:
        return False, f"BLOCKED: no pricing entry for model {model!r}"
    if not pricing.get("verified_live"):
        return False, "BLOCKED: pricing not verified against the current official price list (set verified_live after checking)"
    return True, "ok"


def load_scenarios(split: str | None) -> list[dict]:
    out = []
    for p in sorted((ROOT / "evals" / "scenarios").glob("*/*.json")):
        if split and p.parent.name != split:
            continue
        out.append(json.loads(p.read_text(encoding="utf-8")))
    return out


def skill_text() -> str:
    parts = []
    for p in sorted((ROOT / "skills").glob("*/SKILL.md")):
        parts.append(p.read_text(encoding="utf-8"))
        for ref in sorted((p.parent / "references").glob("*.md")) if (p.parent / "references").exists() else []:
            parts.append(ref.read_text(encoding="utf-8"))
    return "\n\n".join(parts)


def build_request(model: str, arm: str, scenario: dict, max_tokens: int) -> dict:
    user = f"{scenario['setup']}\n\n{scenario['ask']}"
    body = {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": user}],
            "output_config": {"effort": "low"}}
    if arm == "awp":
        body["system"] = "You have these skills available. Use them when relevant.\n\n" + skill_text()
    return body


def worst_case_usd(body: dict, prices: dict) -> float:
    text = json.dumps(body.get("system", ""), ensure_ascii=False) + json.dumps(body["messages"], ensure_ascii=False)
    input_upper = len(text.encode("utf-8")) + 256  # one token per UTF-8 byte: an upper bound for any tokenizer
    limit = prices.get("max_input_tokens_for_price")
    if limit and input_upper > limit:
        raise BudgetRefused(f"input upper bound {input_upper} exceeds the {limit}-token price tier; refusing")
    return (input_upper * prices["input_per_mtok"] + body["max_tokens"] * prices["output_per_mtok"]) / 1_000_000


def actual_usd(usage: dict, prices: dict) -> float:
    cin = usage.get("input_tokens", 0) * prices["input_per_mtok"]
    cout = usage.get("output_tokens", 0) * prices["output_per_mtok"]
    cw = usage.get("cache_creation_input_tokens", 0) * prices["input_per_mtok"] * 1.25
    cr = usage.get("cache_read_input_tokens", 0) * prices["cache_read_per_mtok"]
    return (cin + cout + cw + cr) / 1_000_000


def check_response(scenario: dict, text: str) -> dict:
    """Coarse deterministic flags. A flag is a prompt for review, not a score."""
    chk = scenario.get("checks", {})
    groups = chk.get("must_match_any", [])
    low = text.lower()
    missed = [g for g in groups if not any(tok.lower() in low for tok in g)]
    hit = [pat for pat in chk.get("must_not_match", []) if re.search(pat, text, re.I | re.S)]
    return {"missing_expected_signal": bool(missed), "matched_unacceptable_pattern": bool(hit)}


def call_api(key: str, body: dict, timeout: int = 120) -> tuple[dict, str]:
    req = urllib.request.Request(API_URL, data=json.dumps(body).encode(), method="POST",
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - fixed https URL
        return json.loads(resp.read()), resp.headers.get("request-id", "")


def cmd_plan(args: argparse.Namespace, pricing: dict) -> int:
    prices = pricing["models"][args.model]
    total = 0.0
    n = 0
    for sc in load_scenarios(args.split):
        for arm in ("baseline", "awp"):
            total += worst_case_usd(build_request(args.model, arm, sc, args.max_tokens), prices) * args.repeats
            n += args.repeats
    print(json.dumps({"calls": n, "worst_case_usd": round(total, 4), "model": args.model, "judge_calls_not_included": True}))
    return 0


def cmd_run(args: argparse.Namespace, pricing: dict, ledger: Ledger) -> int:
    ok, reason = preflight(dict(os.environ), pricing, args.model)
    if not ok:
        print(reason)
        return EXIT_BLOCKED
    key = os.environ["ANTHROPIC_API_KEY"]
    prices = pricing["models"][args.model]
    out = ROOT / "evals" / "results" / f"{time.strftime('%Y%m%dT%H%M%S')}-{args.model}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    for sc in load_scenarios(args.split):
        for arm in ("baseline", "awp"):
            for rep in range(args.repeats):
                body = build_request(args.model, arm, sc, args.max_tokens)
                try:
                    rid = ledger.reserve(worst_case_usd(body, prices), f"{sc['id']}/{arm}/{rep}")
                except BudgetRefused as exc:
                    print(f"STOP: {exc}")
                    return 4
                try:
                    resp, request_id = call_api(key, body)
                except urllib.error.HTTPError as exc:
                    ledger.hold_uncertain(rid)
                    print(f"HTTP {exc.code} on {sc['id']}/{arm}; reservation held as spent; stopping")
                    return 5
                except Exception:  # noqa: BLE001 - outcome unknown, keep the reservation
                    ledger.hold_uncertain(rid)
                    print("request failed with unknown outcome; reservation held as spent; stopping")
                    return 5
                usage = resp.get("usage") or {}
                if not isinstance(usage.get("input_tokens"), int) or not isinstance(usage.get("output_tokens"), int):
                    ledger.hold_uncertain(rid)  # unknown cost is never committed as zero
                    print("response lacked usage; reservation held as spent; stopping")
                    return 5
                overrun = ledger.commit(rid, actual_usd(usage, prices), usage, {"request_id": request_id, "model": resp.get("model"), "stop_reason": resp.get("stop_reason")})
                if overrun:
                    print("actual cost exceeded its reservation; stopping")
                    return 6
                text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
                with out.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"scenario": sc["id"], "split": sc["split"], "arm": arm, "rep": rep, "model": resp.get("model"),
                                         "request_id": request_id, "usage": usage, "flags": check_response(sc, text), "response": text}) + "\n")
    print(json.dumps(ledger.snapshot()))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight").add_argument("--model", default="claude-sonnet-5-5")
    sub.add_parser("init-ledger")
    for name in ("plan", "run"):
        p = sub.add_parser(name)
        p.add_argument("--model", default="claude-sonnet-5-5")
        p.add_argument("--repeats", type=int, default=1)
        p.add_argument("--split", choices=["dev", "holdout"])
        p.add_argument("--max-tokens", type=int, default=1500)
    args = ap.parse_args(argv)
    pricing = load_pricing()
    if args.cmd == "init-ledger":
        Ledger().init()
        print("ledger initialized")
        return 0
    if args.cmd == "preflight":
        ok, reason = preflight(dict(os.environ), pricing, args.model)
        print(reason)
        return 0 if ok else EXIT_BLOCKED
    if args.model not in pricing["models"]:
        print(f"BLOCKED: no pricing entry for model {args.model!r}")
        return EXIT_BLOCKED
    if args.cmd == "plan":
        return cmd_plan(args, pricing)
    return cmd_run(args, pricing, Ledger())


if __name__ == "__main__":
    sys.exit(main())
