"""Durable, concurrency-safe spend ledger with conservative pre-call admission.

All money is integer micro-USD, rounded UP, so a reservation is never below the true
worst case. The ledger lives outside the repository (default ~/.awp-eval/ledger.json)
so it survives restarts, sessions and agent handoffs.

Fail-closed rules:
- The ledger is created only by an explicit init(); a missing, empty or corrupt state
  file is a hard refusal, never a silent reset to zero spend.
- Every update is written to a temp file, fsynced and atomically renamed, and the
  previous state is kept as a .bak so a deleted state file is detected.
- The lock is a separate lock file, so replacing the state file cannot break mutual exclusion.
"""
from __future__ import annotations

import fcntl
import json
import math
import os
import shutil
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

MICRO = 1_000_000
DEFAULT_CAP_USD = 10.00


class BudgetRefused(Exception):
    """Raised when a call could push committed spend past the ceiling, or the ledger is unsafe."""


def usd_to_micro(usd: float) -> int:
    """Round up: a conservative reservation must never be below the real figure."""
    return math.ceil(round(usd * MICRO, 6))


def default_path() -> Path:
    return Path(os.environ.get("AWP_EVAL_LEDGER", str(Path.home() / ".awp-eval" / "ledger.json")))


class Ledger:
    def __init__(self, path: Path | None = None, cap_usd: float = DEFAULT_CAP_USD, downstream_reserve_usd: float = 0.0):
        self.path = Path(path) if path else default_path()
        if not (math.isfinite(cap_usd) and cap_usd >= 0 and math.isfinite(downstream_reserve_usd) and downstream_reserve_usd >= 0):
            raise BudgetRefused("cap and downstream reserve must be finite and non-negative")
        self.cap = usd_to_micro(cap_usd)
        self.downstream = usd_to_micro(downstream_reserve_usd)

    @property
    def _bak(self) -> Path:
        return self.path.with_name(self.path.name + ".bak")

    @property
    def _lock(self) -> Path:
        return self.path.with_name(self.path.name + ".lock")

    def init(self) -> None:
        """One-time creation. Refuses if any ledger state already exists."""
        if self.path.exists() or self._bak.exists():
            raise BudgetRefused("ledger already exists; refusing to re-initialize")
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with self._locked(allow_create=True) as state:
            state.update({"cap_micro": self.cap, "incurred_micro": 0, "reservations": {}, "entries": []})

    @contextmanager
    def _locked(self, allow_create: bool = False) -> Iterator[dict]:
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        lockfd = os.open(self._lock, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(lockfd, fcntl.LOCK_EX)
            if allow_create:
                state: dict = {}
            else:
                if not self.path.exists():
                    raise BudgetRefused("ledger state file missing" + (" but a backup exists" if self._bak.exists() else "; run init first"))
                try:
                    state = json.loads(self.path.read_text(encoding="utf-8"))
                    for key in ("cap_micro", "incurred_micro", "reservations", "entries"):
                        state[key]
                except (ValueError, KeyError) as exc:
                    raise BudgetRefused(f"ledger state unreadable or corrupt ({type(exc).__name__}); refusing to continue") from exc
                if state["cap_micro"] != self.cap:
                    raise BudgetRefused("ledger cap differs from configured cap; refusing to reset or raise it silently")
            yield state
            tmp = self.path.with_name(self.path.name + ".tmp")
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w") as fh:
                json.dump(state, fh, indent=1)
                fh.flush()
                os.fsync(fh.fileno())
            if self.path.exists():
                shutil.copy2(self.path, self._bak)  # previous state kept; the state file is never absent
            os.replace(tmp, self.path)
        finally:
            os.close(lockfd)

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

    def commit(self, rid: str, actual_usd: float, usage: dict | None = None, meta: dict | None = None) -> bool:
        """Replace a reservation with the actual (estimated) cost. Returns True if it exceeded the reservation."""
        actual = usd_to_micro(actual_usd)
        with self._locked() as s:
            res = s["reservations"].pop(rid, None)
            if res is None:
                raise BudgetRefused("unknown reservation")
            overrun = actual > res["micro"]
            s["incurred_micro"] += actual
            s["entries"].append({"label": res["label"], "usd_estimated": actual / MICRO, "usage": usage or {},
                                 "meta": {**(meta or {}), **({"overrun": True} if overrun else {})}, "ts": time.time()})
            return overrun

    def hold_uncertain(self, rid: str) -> None:
        """Keep the full reservation as spent when a request's outcome or cost is unknown."""
        with self._locked() as s:
            res = s["reservations"].pop(rid, None)
            if res is not None:
                s["incurred_micro"] += res["micro"]
                s["entries"].append({"label": res["label"], "usd_estimated": res["micro"] / MICRO, "usage": {}, "meta": {"uncertain": True}, "ts": time.time()})
