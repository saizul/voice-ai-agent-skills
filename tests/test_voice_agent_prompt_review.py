import json

from conftest import load_script, run_script

SKILL, SCRIPT = "voice-agent-prompt-review", "prompt_lint.py"
mod = load_script(SKILL, SCRIPT)

GOOD = """You are the virtual assistant for Texas Comfort HVAC. Calls are recorded.
Keep answers short: one or two sentences.
Business hours are 8am to 6pm; after hours take a callback.
Collect name, phone, address, zip code, issue and preferred time. Read back the phone number.
Emergency: if the caller smells gas, sees fire or a carbon monoxide alarm, tell them to leave and call 911,
then transfer to a human. Never confirm an appointment; say the team will confirm.
If the caller asks for a person, transfer to a team member."""


def checks(text, fields=None):
    return {f["check"] for f in mod.lint(text, fields)}


def test_good_prompt_clean():
    assert mod.lint(GOOD, ["name", "phone", "zip_code"]) == []


def test_empty_prompt_flags_core_gaps():
    assert {"disclosure", "emergency", "handoff", "readback", "brevity"} <= checks("Be helpful.")


def test_promise_flagged():
    assert "promise" in checks("Tell them: your appointment is confirmed.")


def test_promise_ok_when_forbidden():
    assert "promise" not in checks(GOOD + "\nNever say 'your appointment is confirmed'.")


def test_secret_flagged():
    fake = "sk-" + "a1B2c3D4e5F6g7H8i9J0"
    assert "secret" in checks(GOOD + f"\nAPI key {fake}")


def test_missing_field():
    assert "intake-field" in checks(GOOD, ["property_type"])


def test_length():
    assert "length" in checks(GOOD + " word" * 2600)


def test_cli(tmp_path):
    f = tmp_path / "p.md"
    f.write_text("Be helpful.")
    r = run_script(SKILL, SCRIPT, str(f), "--json")
    assert r.returncode == 1 and json.loads(r.stdout)[0]["severity"] == "high"
    f.write_text(GOOD)
    assert run_script(SKILL, SCRIPT, str(f)).returncode == 0
    assert run_script(SKILL, SCRIPT, str(tmp_path / "none.md")).returncode == 2
