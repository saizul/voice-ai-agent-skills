import copy
import json
from datetime import date

from conftest import load_script, run_script

SKILL, SCRIPT = "call-intake-validator", "intake_check.py"
mod = load_script(SKILL, SCRIPT)
TODAY = date(2026, 12, 1)
REC = {
    "call_id": "call_demo_001",
    "customer": {"first_name": "John", "phone": "+12025550142", "email": "john@example.com", "zip_code": "77001"},
    "service": {"category": "AC Repair", "issue": "not cooling", "urgency": "High"},
    "booking": {"preferred_date": "2026-12-02", "timezone": "America/Chicago", "status": "Requested"},
    "human_escalation": False,
    "call_outcome": "Booking Requested",
}


def fields(rec):
    return {p["field"] for p in mod.check(rec, mod.DEFAULT_SPEC, TODAY)}


def edit(path, value):
    rec = copy.deepcopy(REC)
    cur = rec
    *head, last = path.split(".")
    for h in head:
        cur = cur[h]
    cur[last] = value
    return rec


def test_valid():
    assert mod.check(REC, mod.DEFAULT_SPEC, TODAY) == []


def test_required_and_formats():
    assert "customer.first_name" in fields(edit("customer.first_name", " "))
    assert "customer.phone" in fields(edit("customer.phone", "202 555 0142"))
    assert "customer.email" in fields(edit("customer.email", "john@"))
    assert "customer.zip_code" in fields(edit("customer.zip_code", "7700"))


def test_dates_enums_tz():
    assert "booking.preferred_date" in fields(edit("booking.preferred_date", "2026-11-01"))
    assert "booking.preferred_date" in fields(edit("booking.preferred_date", "tomorrow"))
    assert "service.urgency" in fields(edit("service.urgency", "ASAP"))
    assert "booking.timezone" in fields(edit("booking.timezone", "Texas/Houston"))


def test_logic_rules():
    assert "human_escalation" in fields(edit("service.urgency", "Emergency"))
    assert "booking.status" in fields(edit("booking.status", "Confirmed"))


def test_load_formats():
    one = json.dumps(REC)
    assert len(mod.load_records(one)) == 1
    assert len(mod.load_records(f"[{one},{one}]")) == 2
    assert len(mod.load_records(f"{one}\n{one}\n")) == 2


def test_cli(tmp_path):
    good = dict(REC, booking=dict(REC["booking"], preferred_date="2999-01-01"))
    f = tmp_path / "r.jsonl"
    f.write_text(json.dumps(good) + "\n" + json.dumps(dict(good, call_id="")) + "\n")
    r = run_script(SKILL, SCRIPT, str(f), "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["invalid"] == 1
    spec = run_script(SKILL, SCRIPT, "-", "--print-spec")
    assert "required" in json.loads(spec.stdout)
