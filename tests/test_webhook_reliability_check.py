import json

import pytest

from conftest import load_script, run_script

SKILL, SCRIPT = "webhook-reliability-check", "event_audit.py"
mod = load_script(SKILL, SCRIPT)
EVENTS = [
    {"event_id": "e1", "received_at": "2026-12-01T10:00:00Z", "payload": {"a": 1}},
    {"event_id": "e1", "received_at": "2026-12-01T10:00:05Z", "payload": {"a": 1}},
    {"event_id": "e2", "received_at": "2026-12-01T09:59:00Z", "payload": {"b": 2}},
    {"event_id": "e3", "received_at": "2026-12-01T10:01:00Z", "payload": {"b": 2}},
]


def test_audit():
    rep = mod.audit(EVENTS, ["e1", "e1", "e2"])
    assert rep["duplicate_ids"] == {"e1": 2}
    assert rep["same_payload_different_ids"] == [["e2", "e3"]]
    assert rep["out_of_order"] == 1
    assert rep["processed_more_than_once"] == {"e1": 2}


def test_audit_clean():
    rep = mod.audit(EVENTS[2:3])
    assert rep["duplicate_ids"] == {} and rep["missing_event_id"] == 0


def test_retry_plan():
    plan = mod.retry_plan(3, 30, 4, 300, False)
    assert [p["delay_s"] for p in plan] == [30, 120, 300]
    assert plan[-1]["max_wait_s"] == 450
    with pytest.raises(ValueError):
        mod.retry_plan(0, 30, 4, 300, False)


@pytest.mark.parametrize(
    "code,word", [(429, "retry"), (503, "retry"), (401, "permanent"), (422, "permanent"), (200, "success")]
)
def test_classify(code, word):
    assert mod.classify(code).startswith(word)


def test_cli(tmp_path):
    ev = tmp_path / "e.jsonl"
    ev.write_text("\n".join(json.dumps(e) for e in EVENTS))
    pr = tmp_path / "p.jsonl"
    pr.write_text('{"event_id": "e1"}\n{"event_id": "e1"}\n')
    r = run_script(SKILL, SCRIPT, "audit", str(ev), "--processed", str(pr), "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["processed_more_than_once"] == {"e1": 2}
    assert run_script(SKILL, SCRIPT, "audit", str(ev)).returncode == 0
    r = run_script(SKILL, SCRIPT, "retry-plan", "--attempts", "2", "--status", "429", "--json")
    assert json.loads(r.stdout)["status"]["429"] == "retry"
