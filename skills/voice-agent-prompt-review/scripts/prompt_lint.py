#!/usr/bin/env python3
"""Lint a voice AI receptionist system prompt for safety, disclosure and intake gaps.

Reads a prompt file (Markdown or text) and reports missing behaviours that cause real
problems on live calls: no AI disclosure, no emergency path, no human handoff, promises of
confirmed bookings, unbounded answers, no read-back of phone numbers, and pasted secrets.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CHECKS = [
    (
        "disclosure",
        "high",
        r"\b(virtual assistant|ai assistant|automated assistant|i am an ai|i'm an ai|ai receptionist)\b",
        "Say the caller is talking to an AI or virtual assistant in the greeting.",
    ),
    (
        "emergency",
        "high",
        r"\b(emergenc\w*|911|gas leak|carbon monoxide|fire|smell gas|safety)\b",
        "Add an emergency path: safety instructions, no repair advice, immediate human escalation.",
    ),
    (
        "handoff",
        "high",
        r"\b(transfer|hand ?off|handover|human|live agent|team member|call ?back)\b",
        "Explain when and how to hand the call to a person, and what to say if nobody answers.",
    ),
    (
        "readback",
        "medium",
        r"\b(read (it )?back|repeat (it )?back|confirm (the|their|your) (number|phone|email|address)|spell)\b",
        "Ask the agent to read back phone numbers, emails and addresses.",
    ),
    (
        "brevity",
        "medium",
        r"\b(short|brief|concise|one or two sentences|one sentence|keep (answers|responses) short)\b",
        "Voice answers must be short; say so explicitly.",
    ),
    (
        "recording",
        "low",
        r"\b(record(ed|ing)?|transcrib\w*)\b",
        "Mention call recording or transcription disclosure if calls are recorded.",
    ),
    (
        "hours",
        "low",
        r"\b(business hours|opening hours|after hours|open (from|between)|closed)\b",
        "Give business hours and the after-hours behaviour.",
    ),
]
PROMISE_RE = re.compile(r"\b(your appointment is confirmed|i have booked|guarantee[sd]?|we will be there at)\b", re.I)
SAFE_PROMISE_RE = re.compile(r"\b(never|do not|don't|must not)\b[^.\n]{0,80}\b(confirm|guarantee|promise)", re.I)
SECRET_RE = re.compile(r"\b(sk-[A-Za-z0-9]{16,}|pat-[a-z0-9-]{20,}|AKIA[0-9A-Z]{16}|xox[bp]-[A-Za-z0-9-]{10,})\b")
SEV = {"info": 0, "low": 1, "medium": 2, "high": 3}


def lint(text: str, fields: list[str] | None = None) -> list[dict]:
    findings = []
    low = text.lower()
    for code, sev, pattern, fix in CHECKS:
        if not re.search(pattern, low):
            findings.append({"check": code, "severity": sev, "message": fix})
    for m in PROMISE_RE.finditer(text):
        line = text[: m.start()].count("\n") + 1
        if not SAFE_PROMISE_RE.search(text):
            findings.append(
                {
                    "check": "promise",
                    "severity": "high",
                    "line": line,
                    "message": f"'{m.group(0)}' promises an outcome; say the request is recorded instead.",
                }
            )
    for m in SECRET_RE.finditer(text):
        line = text[: m.start()].count("\n") + 1
        findings.append(
            {
                "check": "secret",
                "severity": "high",
                "line": line,
                "message": "A credential-like value is in the prompt. Remove it and rotate it.",
            }
        )
    for field in fields or []:
        words = field.replace("_", " ").lower()
        if words not in low and field.lower() not in low:
            findings.append(
                {
                    "check": "intake-field",
                    "severity": "medium",
                    "message": f"Required intake field '{field}' is never mentioned.",
                }
            )
    words = len(text.split())
    if words > 2500:
        findings.append(
            {
                "check": "length",
                "severity": "low",
                "message": f"Prompt is {words} words; long prompts slow first response. Move reference data to tools.",
            }
        )
    return sorted(findings, key=lambda f: -SEV[f["severity"]])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt", help="prompt file, or - for stdin")
    ap.add_argument("--fields", default="", help="comma-separated intake fields that must be collected")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["low", "medium", "high"], default="high")
    a = ap.parse_args(argv)
    try:
        text = sys.stdin.read() if a.prompt == "-" else Path(a.prompt).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    findings = lint(text, [f.strip() for f in a.fields.split(",") if f.strip()])
    if a.json:
        print(json.dumps(findings, indent=2))
    else:
        for f in findings:
            loc = f" (line {f['line']})" if "line" in f else ""
            print(f"{f['severity']:<6} {f['check']:<12} {f['message']}{loc}")
        print(f"{len(findings)} finding(s)")
    return 1 if any(SEV[f["severity"]] >= SEV[a.fail_on] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
