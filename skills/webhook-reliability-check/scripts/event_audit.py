#!/usr/bin/env python3
"""Audit webhook event logs for duplicates and replays, and plan bounded retries.

audit: read JSON Lines of received events (event_id, type, received_at, optional payload)
and report duplicate event IDs, the same payload under different IDs, events processed
more than once (from an optional processed log), and out-of-order timestamps.

retry-plan: print a bounded exponential backoff schedule with optional full jitter, and
classify HTTP status codes as retryable or permanent.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime

RETRYABLE = {408, 425, 429, 500, 502, 503, 504}


def _ts(value):
    if value is None:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def payload_hash(event: dict) -> str | None:
    body = event.get("payload")
    if body is None:
        return None
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


def audit(events: list[dict], processed: list[str] | None = None) -> dict:
    ids = Counter(e.get("event_id") for e in events)
    missing_id = sum(1 for e in events if not e.get("event_id"))
    dup_ids = {k: v for k, v in ids.items() if k and v > 1}
    by_hash = defaultdict(set)
    for e in events:
        h = payload_hash(e)
        if h and e.get("event_id"):
            by_hash[h].add(e["event_id"])
    same_payload = [sorted(v) for v in by_hash.values() if len(v) > 1]
    out_of_order = 0
    last = None
    for e in events:
        t = _ts(e.get("received_at"))
        if t and last and t < last:
            out_of_order += 1
        last = t or last
    proc = Counter(processed or [])
    double = {k: v for k, v in proc.items() if v > 1}
    return {
        "events": len(events),
        "unique_ids": len([k for k in ids if k]),
        "missing_event_id": missing_id,
        "duplicate_ids": dup_ids,
        "same_payload_different_ids": same_payload,
        "out_of_order": out_of_order,
        "processed_more_than_once": double,
    }


def retry_plan(attempts: int, base: float, factor: float, cap: float, jitter: bool) -> list[dict]:
    if attempts < 1 or base <= 0 or factor < 1 or cap <= 0:
        raise ValueError("attempts >= 1, base > 0, factor >= 1 and cap > 0 are required")
    plan, total = [], 0.0
    for n in range(1, attempts + 1):
        delay = min(cap, base * factor ** (n - 1))
        total += delay
        plan.append(
            {
                "attempt": n,
                "delay_s": round(delay, 3),
                "max_wait_s": round(total, 3),
                "jitter": f"0-{round(delay, 3)}s (full jitter)" if jitter else "none",
            }
        )
    return plan


def classify(status: int) -> str:
    if status in RETRYABLE:
        return "retry"
    if 200 <= status < 300:
        return "success"
    if 400 <= status < 500:
        return "permanent: fix the request or credentials, do not retry"
    if status >= 500:
        return "retry with care: server error"
    return "unknown"


def _jsonl(path):
    with sys.stdin if path == "-" else open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("audit", help="audit a JSONL event log")
    a1.add_argument("events")
    a1.add_argument("--processed", help="JSONL of processed records with event_id (e.g. CRM writes)")
    a1.add_argument("--json", action="store_true")
    a2 = sub.add_parser("retry-plan", help="bounded exponential backoff schedule")
    a2.add_argument("--attempts", type=int, default=5)
    a2.add_argument("--base", type=float, default=30)
    a2.add_argument("--factor", type=float, default=4)
    a2.add_argument("--cap", type=float, default=900)
    a2.add_argument("--jitter", action="store_true")
    a2.add_argument("--status", type=int, nargs="*", default=[], help="HTTP codes to classify")
    a2.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "audit":
            events = _jsonl(a.events)
            processed = [r.get("event_id") for r in _jsonl(a.processed)] if a.processed else None
            rep = audit(events, processed)
            if a.json:
                print(json.dumps(rep, indent=2))
            else:
                for k, v in rep.items():
                    print(f"{k}: {v}")
            bad = bool(rep["processed_more_than_once"] or rep["missing_event_id"])
            return 1 if bad else 0
        plan = retry_plan(a.attempts, a.base, a.factor, a.cap, a.jitter)
        codes = {str(s): classify(s) for s in a.status}
        if a.json:
            print(json.dumps({"plan": plan, "status": codes}, indent=2))
        else:
            for p in plan:
                print(f"attempt {p['attempt']}: wait {p['delay_s']}s (total {p['max_wait_s']}s), jitter {p['jitter']}")
            for k, v in codes.items():
                print(f"HTTP {k}: {v}")
        return 0
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
