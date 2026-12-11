"""Durable, concurrency-safe spend ledger with conservative pre-call admission.

All money is integer micro-USD to avoid float drift. The ledger lives outside the
repository (default ~/.awp-eval/ledger.json, mode 0600) so it survives restarts,
sessions and agent handoffs. Admission is fail-closed: any doubt refuses the call.
"""
from __future__ import annotations

import fcntl
import json
import os
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

MICRO = 1_000_000
DEFAULT_CAP_USD = 10.00


class BudgetRefused(Exception):
    """Raised when a call could push committed spend past the ceiling."""


def usd_to_micro(usd: float) -> int:
    return int(round(usd * MICRO))


def default_path() -> Path:
    return Path(os.environ.get("AWP_EVAL_LEDGER", str(Path.home() / ".awp-eval" / "ledger.json")))


class Ledger:
    def __init__(self, path: Path | None = None, cap_usd: float = DEFAULT_CAP_USD, downstream_reserve_usd: float = 0.0):
        self.path = Path(path) if path else default_path()
        self.cap = usd_to_micro(cap_usd)
        self.downstream = usd_to_micro(downstream_reserve_usd)

    @contextmanager
    def _locked(self) -> Iterator[dict]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o600)
        with os.fdopen(fd, "r+") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            raw = fh.read()
            state = json.loads(raw) if raw.strip() else {"cap_micro": self.cap, "incurred_micro": 0, "reservations": {}, "entries": []}
            if state["cap_micro"] != self.cap:
                raise BudgetRefused("ledger cap differs from configured cap; refusing to reset or raise it silently")
            yield state
            fh.seek(0)
            fh.truncate()
            json.dump(state, fh, indent=1)
            fh.flush()
            os.fsync(fh.fileno())

    def snapshot(self) -> dict:
        with self._locked() as s:
            reserved = sum(r["micro"] for r in s["reservations"].values())
            return {"cap_usd": s["cap_micro"] / MICRO, "incurred_usd": s["incurred_micro"] / MICRO,
                    "reserved_usd": reserved / MICRO,
                    "remaining_usd": (s["cap_micro"] - s["incurred_micro"] - reserved) / MICRO}

    def reserve(self, worst_case_usd: float, label: str, *, downstream: bool = False) -> str:
        """Reserve the maximum possible cost of one call, or raise BudgetRefused."""
        worst = usd_to_micro(worst_case_usd)
        if worst <= 0:
            raise BudgetRefused("worst-case cost must be positive; indeterminate cost fails closed")
        with self._locked() as s:
            reserved = sum(r["micro"] for r in s["reservations"].values())
            hold_back = 0 if downstream else self.downstream
            if s["incurred_micro"] + reserved + worst + hold_back > s["cap_micro"]:
                raise BudgetRefused(f"admission refused for {label}: would exceed ${s['cap_micro'] / MICRO:.2f} ceiling")
            rid = uuid.uuid4().hex
            s["reservations"][rid] = {"micro": worst, "label": label, "ts": time.time()}
            return rid

    def commit(self, rid: str, actual_usd: float, usage: dict | None = None, meta: dict | None = None) -> None:
        """Replace a reservation with the actual (estimated) cost. Never lowers below zero."""
        actual = usd_to_micro(actual_usd)
        with self._locked() as s:
            res = s["reservations"].pop(rid, None)
            if res is None:
                raise BudgetRefused("unknown reservation")
            if actual > res["micro"]:
                # Cost exceeded the reserved worst case: record the true figure and flag it.
                meta = {**(meta or {}), "overrun": True}
            s["incurred_micro"] += actual
            s["entries"].append({"label": res["label"], "usd_estimated": actual / MICRO, "usage": usage or {}, "meta": meta or {}, "ts": time.time()})

    def hold_uncertain(self, rid: str) -> None:
        """Keep the full reservation as spent when a request's outcome is unknown (timeout, lost response)."""
        with self._locked() as s:
            res = s["reservations"].pop(rid, None)
            if res is not None:
                s["incurred_micro"] += res["micro"]
                s["entries"].append({"label": res["label"], "usd_estimated": res["micro"] / MICRO, "usage": {}, "meta": {"uncertain": True}, "ts": time.time()})
