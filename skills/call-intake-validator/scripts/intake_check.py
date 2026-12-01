#!/usr/bin/env python3
"""Validate structured call intake records produced by a voice or chat agent.

Checks required fields, E.164 phone numbers, emails, postal codes, dates, enum values and
IANA time zones, for one JSON object, a JSON array or JSON Lines. Field paths use dots
(customer.phone). Rules come from a spec file or the built-in home-services default.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python 3.8
    ZoneInfo = None  # type: ignore

DEFAULT_SPEC = {
    "required": ["call_id", "customer.first_name", "customer.phone", "service.category", "service.issue"],
    "phone": ["customer.phone"],
    "email": ["customer.email"],
    "postal": {"customer.zip_code": "US"},
    "date": ["booking.preferred_date"],
    "enum": {
        "service.urgency": ["Emergency", "High", "Normal", "Low"],
        "booking.status": ["Requested", "Pending", "Confirmed", "Rescheduled", "Assigned", "Completed", "Cancelled"],
    },
    "timezone": ["booking.timezone"],
}
E164 = re.compile(r"^\+[1-9]\d{7,14}$")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
POSTAL = {
    "US": r"^\d{5}(-\d{4})?$",
    "UK": r"^[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}$",
    "BD": r"^\d{4}$",
    "CA": r"^[A-Z]\d[A-Z] ?\d[A-Z]\d$",
}


def get(obj, path):
    cur = obj
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def check(record: dict, spec: dict, today: date | None = None) -> list[dict]:
    today = today or date.today()
    out = []

    def bad(path, msg):
        out.append({"field": path, "message": msg})

    for path in spec.get("required", []):
        v = get(record, path)
        if v is None or (isinstance(v, str) and not v.strip()):
            bad(path, "required field is missing or empty")
    for path in spec.get("phone", []):
        v = get(record, path)
        if v and not E164.match(str(v)):
            bad(path, f"'{v}' is not E.164 (+ country code and digits, no spaces)")
    for path in spec.get("email", []):
        v = get(record, path)
        if v and not EMAIL.match(str(v)):
            bad(path, f"'{v}' is not a valid email address")
    for path, country in spec.get("postal", {}).items():
        v = get(record, path)
        rx = POSTAL.get(country.upper())
        if v and rx and not re.match(rx, str(v).upper()):
            bad(path, f"'{v}' is not a valid {country} postal code")
    for path in spec.get("date", []):
        v = get(record, path)
        if v:
            try:
                d = date.fromisoformat(str(v))
            except ValueError:
                bad(path, f"'{v}' is not an ISO date (YYYY-MM-DD)")
            else:
                if d < today:
                    bad(path, f"{d} is in the past")
    for path, allowed in spec.get("enum", {}).items():
        v = get(record, path)
        if v is not None and v not in allowed:
            bad(path, f"'{v}' is not one of {', '.join(allowed)}")
    for path in spec.get("timezone", []):
        v = get(record, path)
        if v and ZoneInfo is not None:
            try:
                ZoneInfo(str(v))
            except Exception:
                bad(path, f"'{v}' is not an IANA time zone")
    if record.get("human_escalation") is False and get(record, "service.urgency") == "Emergency":
        bad("human_escalation", "emergency call without human escalation")
    if get(record, "booking.status") == "Confirmed" and record.get("call_outcome") == "Booking Requested":
        bad("booking.status", "status Confirmed but outcome says only requested")
    return out


def load_records(text: str) -> list[dict]:
    text = text.strip()
    if not text:
        return []
    if text[0] == "[":
        return json.loads(text)
    try:
        return [json.loads(text)]
    except json.JSONDecodeError:
        return [json.loads(line) for line in text.splitlines() if line.strip()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("records", help="JSON, JSON array or JSONL file, or - for stdin")
    ap.add_argument("--spec", help="JSON spec file (default: built-in home-services spec)")
    ap.add_argument("--print-spec", action="store_true", help="print the default spec and exit")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.print_spec:
        print(json.dumps(DEFAULT_SPEC, indent=2))
        return 0
    try:
        text = sys.stdin.read() if a.records == "-" else Path(a.records).read_text(encoding="utf-8")
        records = load_records(text)
        spec = json.loads(Path(a.spec).read_text(encoding="utf-8")) if a.spec else DEFAULT_SPEC
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    report = []
    for i, rec in enumerate(records):
        problems = check(rec, spec)
        if problems:
            report.append({"index": i, "id": rec.get("call_id") or rec.get("event_id"), "problems": problems})
    if a.json:
        print(json.dumps({"records": len(records), "invalid": len(report), "details": report}, indent=2))
    else:
        for r in report:
            for p in r["problems"]:
                print(f"record {r['index']} ({r['id']}): {p['field']}: {p['message']}")
        print(f"{len(records)} record(s), {len(report)} with problems")
    return 1 if report else 0


if __name__ == "__main__":
    sys.exit(main())
