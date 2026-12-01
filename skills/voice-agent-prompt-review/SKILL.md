---
name: voice-agent-prompt-review
description: Review and improve system prompts for inbound voice AI receptionists (Retell, Vapi, Twilio-based or custom) with a linter script that flags missing AI disclosure, no emergency or safety path, no human handoff, promises of confirmed bookings, no read-back of phone numbers, long answers, missing intake fields and pasted API keys. Use when the user asks to write, review or harden a voice agent prompt, a phone receptionist script, or wants to know why their voice agent over-promises or mishandles emergencies.
license: MIT
compatibility: Python 3.8+ standard library only. Reads a local prompt file; offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Voice agent prompt review

A voice receptionist speaks for a business in real time. The prompt decides whether it
discloses that it is an AI, handles a gas leak call safely, and avoids promising a
technician it cannot book. Check those behaviours with the script, then fix the prompt.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Review my Vapi/Retell prompt", "write a receptionist prompt for a plumbing company"
- The agent confirms bookings it never made, gives repair advice in emergencies, or rambles

## When not to use

- Validating the structured data the agent produced: `call-intake-validator`
- Webhook duplicates and retries in the backend: `webhook-reliability-check`

## Workflow

1. Get the prompt as a file. Ask which fields the business must collect.
2. Run the linter:
   `python3 scripts/prompt_lint.py prompt.md --fields name,phone,address,zip_code,issue,preferred_time`
3. For each finding, fix the prompt using [the checklist](references/prompt-checklist.md).
   Keep the business's own wording where it is already fine.
4. Re-run until no high findings remain, and show the user a diff of the changes.
5. Suggest three test calls: a normal booking, an emergency (gas smell), and a caller who
   asks for a person.

## Output

- The finding list (severity, check, message), the revised prompt or a diff, and the test calls.
- Never paste API keys back to the user; if the script reports `secret`, tell them to rotate it.
