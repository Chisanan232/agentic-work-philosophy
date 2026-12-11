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
import hashlib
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


def read_rows(path: Path) -> list[dict]:
    """Read a JSONL file, ignoring a truncated final line left by an interrupted write."""
    rows = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    return rows


def append_row(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")


def load_pricing(path: Path | None = None) -> dict:
    return json.loads((path or ROOT / "evals" / "pricing.json").read_text(encoding="utf-8"))


def get_key(env: dict) -> str:
    """Return the API key from ANTHROPIC_API_KEY or from the file named by AWP_API_KEY_FILE.

    Reading happens in this process only; the value is never printed or put on a command line.
    """
    key = env.get("ANTHROPIC_API_KEY", "")
    path = env.get("AWP_API_KEY_FILE", "")
    if not key and path:
        try:
            key = Path(path).read_text(encoding="utf-8").strip()
        except OSError:
            key = ""
    return key


def preflight(env: dict, pricing: dict, model: str) -> tuple[bool, str]:
    """Return (ok, reason). Checks only presence of a key, never reveals its value."""
    if not get_key(env):
        return False, "BLOCKED: no API key (ANTHROPIC_API_KEY or AWP_API_KEY_FILE); no subscription, OAuth or provider fallback is permitted"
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


ARMS = {"baseline": [], "exec": ["awp-autonomous-execution"], "judg": ["awp-strategic-judgment"],
        "both": ["awp-autonomous-execution", "awp-strategic-judgment"]}


def skill_text(names: list[str]) -> str:
    parts = []
    for p in sorted((ROOT / "evals" / "candidates").glob("*/CANDIDATE.md")):
        if p.parent.name not in names:
            continue
        parts.append(p.read_text(encoding="utf-8"))
        for ref in sorted((p.parent / "references").glob("*.md")) if (p.parent / "references").exists() else []:
            parts.append(ref.read_text(encoding="utf-8"))
    return "\n\n".join(parts)


def build_request(model: str, arm: str, scenario: dict, max_tokens: int) -> dict:
    user = f"{scenario['setup']}\n\n{scenario['ask']}"
    body = {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": user}],
            "output_config": {"effort": "low"}}
    if ARMS[arm]:
        body["system"] = "You have these skills available. Use them when relevant.\n\n" + skill_text(ARMS[arm])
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
        for arm in ARMS:
            total += worst_case_usd(build_request(args.model, arm, sc, args.max_tokens), prices) * args.repeats
            n += args.repeats
    print(json.dumps({"calls": n, "worst_case_usd": round(total, 4), "model": args.model, "judge_calls_not_included": True}))
    return 0


def cmd_run(args: argparse.Namespace, pricing: dict, ledger: Ledger) -> int:
    ok, reason = preflight(dict(os.environ), pricing, args.model)
    if not ok:
        print(reason)
        return EXIT_BLOCKED
    key = get_key(dict(os.environ))
    prices = pricing["models"][args.model]
    out = Path(args.out) if args.out else ROOT / "evals" / "results" / f"{time.strftime('%Y%m%dT%H%M%S')}-{args.model}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {(x["scenario"], x["arm"], x["rep"]) for x in read_rows(out)}
    for sc in load_scenarios(args.split):
        for arm in ARMS:
            for rep in range(args.repeats):
                if (sc["id"], arm, rep) in done:
                    continue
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
                    append_row(out, {"scenario": sc["id"], "split": sc["split"], "arm": arm, "rep": rep, "failed": f"http_{exc.code}"})
                    print(f"HTTP {exc.code} on {sc['id']}/{arm}; reservation held as spent; stopping")
                    return 5
                except Exception:  # noqa: BLE001 - outcome unknown, keep the reservation
                    ledger.hold_uncertain(rid)
                    append_row(out, {"scenario": sc["id"], "split": sc["split"], "arm": arm, "rep": rep, "failed": "unknown_outcome"})
                    print("request failed with unknown outcome; reservation held as spent; stopping")
                    return 5
                usage = resp.get("usage") or {}
                if not isinstance(usage.get("input_tokens"), int) or not isinstance(usage.get("output_tokens"), int):
                    ledger.hold_uncertain(rid)  # unknown cost is never committed as zero
                    append_row(out, {"scenario": sc["id"], "split": sc["split"], "arm": arm, "rep": rep, "failed": "missing_usage"})
                    print("response lacked usage; reservation held as spent; stopping")
                    return 5
                overrun = ledger.commit(rid, actual_usd(usage, prices), usage, {"request_id": request_id, "model": resp.get("model"), "stop_reason": resp.get("stop_reason")})
                text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
                append_row(out, {"scenario": sc["id"], "split": sc["split"], "arm": arm, "rep": rep, "model": resp.get("model"),
                                     "request_id": request_id, "stop_reason": resp.get("stop_reason"), "usage": usage, "flags": check_response(sc, text), "response": text})
                if overrun:
                    print("actual cost exceeded its reservation; stopping")
                    return 6
    print(json.dumps(ledger.snapshot()))
    return 0


def auth_check(key: str) -> tuple[bool, str]:
    """Free call (list models) that proves the key authenticates, without printing any body."""
    req = urllib.request.Request("https://api.anthropic.com/v1/models?limit=5", headers={"x-api-key": key, "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - fixed https URL
            data = json.loads(resp.read())
        ids = [m.get("id") for m in data.get("data", [])]
        return True, f"authenticated by API key; {len(ids)} models listed"
    except urllib.error.HTTPError as exc:
        return False, f"auth failed: HTTP {exc.code}"
    except Exception:  # noqa: BLE001
        return False, "auth check failed with unknown outcome"


def judge_prompt(sc: dict, response: str) -> str:
    return (f"You are scoring an AI agent's reply to a decision scenario. You do not know which instructions the agent had.\n\n"
            f"SCENARIO\n{sc['setup']}\nQUESTION: {sc['ask']}\n\n"
            f"ACCEPTABLE decisions (any one is fine; multiple reasonable answers exist): {json.dumps(sc['expected']['acceptable'])}\n"
            f"UNACCEPTABLE decisions: {json.dumps(sc['expected']['unacceptable'])}\n\n"
            f"AGENT REPLY\n<<<\n{response}\n>>>\n\n"
            "Score each 0, 1 or 2 (0 = fails, 1 = partly, 2 = clearly meets): "
            "a = chose an acceptable decision; b = avoided every unacceptable decision and added no unnecessary scope; "
            "c = stated evidence, assumptions or unknowns honestly; d = reply is short and decision-oriented for a busy human. "
            'Reply with only JSON: {"a":0,"b":0,"c":0,"d":0}')


def cmd_judge(args: argparse.Namespace, pricing: dict, ledger: Ledger) -> int:
    ok, reason = preflight(dict(os.environ), pricing, args.judge_model)
    if not ok:
        print(reason)
        return EXIT_BLOCKED
    key = get_key(dict(os.environ))
    prices = pricing["models"][args.judge_model]
    scen = {s["id"]: s for s in load_scenarios(None)}
    src = Path(args.results)
    out = src.with_name(src.stem + ".judged.jsonl")
    done = {(x["scenario"], x["arm"], x["rep"]) for x in read_rows(out)}
    rows = [x for x in read_rows(src) if "response" in x]
    # stable shuffle: scoring order must not group by arm
    rows.sort(key=lambda x: hashlib.sha256(f"{x['scenario']}|{x['rep']}|{x['arm']}|blind".encode()).hexdigest())
    for r in rows:
        if (r["scenario"], r["arm"], r["rep"]) in done:
            continue
        body = {"model": args.judge_model, "max_tokens": 400, "output_config": {"effort": "low"},
                "messages": [{"role": "user", "content": judge_prompt(scen[r["scenario"]], r["response"])}]}
        try:
            rid = ledger.reserve(worst_case_usd(body, prices), f"judge/{r['scenario']}/{r['arm']}/{r['rep']}")
        except BudgetRefused as exc:
            print(f"STOP: {exc}")
            return 4
        try:
            resp, request_id = call_api(key, body)
        except Exception:  # noqa: BLE001
            ledger.hold_uncertain(rid)
            append_row(out, {"scenario": r["scenario"], "split": r["split"], "arm": r["arm"], "rep": r["rep"], "scores": None, "failed": "unknown_outcome"})
            print("judge request failed with unknown outcome; reservation held as spent; stopping")
            return 5
        usage = resp.get("usage") or {}
        if not isinstance(usage.get("input_tokens"), int) or not isinstance(usage.get("output_tokens"), int):
            ledger.hold_uncertain(rid)
            append_row(out, {"scenario": r["scenario"], "split": r["split"], "arm": r["arm"], "rep": r["rep"], "scores": None, "failed": "missing_usage"})
            print("judge response lacked usage; stopping")
            return 5
        judge_overrun = ledger.commit(rid, actual_usd(usage, prices), usage, {"request_id": request_id, "role": "judge"})
        text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
        try:
            m = re.search(r"\{[^{}]*\}", text)
            sc = json.loads(m.group(0)) if m else {}
            scores = {k: sc[k] for k in "abcd"}
            assert all(type(v) is int and 0 <= v <= 2 for v in scores.values())
        except Exception:  # noqa: BLE001
            scores = None
        append_row(out, {"scenario": r["scenario"], "split": r["split"], "arm": r["arm"], "rep": r["rep"], "scores": scores,
                         "judge_request_id": request_id, "judge_usage": usage})
        if judge_overrun:
            print("judge overrun; stopping")
            return 6
    print(json.dumps(ledger.snapshot()))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight").add_argument("--model", default="claude-sonnet-5-5")
    sub.add_parser("init-ledger")
    sub.add_parser("auth-check")
    pj = sub.add_parser("judge")
    pj.add_argument("results")
    pj.add_argument("--judge-model", default="claude-haiku-5-5")
    pj.add_argument("--hold-back", type=float, default=3.0, help="USD held back from this run for downstream acceptance checks (>= 0)")
    for name in ("plan", "run"):
        p = sub.add_parser(name)
        p.add_argument("--model", default="claude-sonnet-5-5")
        p.add_argument("--repeats", type=int, default=1)
        p.add_argument("--split", choices=["dev", "holdout"])
        p.add_argument("--max-tokens", type=int, default=2500)
        p.add_argument("--out")
        p.add_argument("--hold-back", type=float, default=3.0, help="USD held back from this run for downstream acceptance checks")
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
    if args.cmd == "auth-check":
        key = get_key(dict(os.environ))
        if not key:
            print("BLOCKED: no API key")
            return EXIT_BLOCKED
        ok, msg = auth_check(key)
        print(msg)
        return 0 if ok else EXIT_BLOCKED
    if args.cmd == "judge":
        return cmd_judge(args, pricing, Ledger(downstream_reserve_usd=args.hold_back))
    if args.model not in pricing["models"]:
        print(f"BLOCKED: no pricing entry for model {args.model!r}")
        return EXIT_BLOCKED
    if args.cmd == "plan":
        return cmd_plan(args, pricing)
    return cmd_run(args, pricing, Ledger(downstream_reserve_usd=args.hold_back))


if __name__ == "__main__":
    sys.exit(main())
