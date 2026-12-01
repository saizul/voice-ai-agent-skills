---
name: call-intake-validator
description: Validate structured call or chat intake records produced by AI agents before they reach a CRM, with a script that checks required fields, E.164 phone numbers, emails, postal codes, ISO dates in the future, enum values like urgency and booking status, IANA time zones, emergencies without human escalation and bookings marked confirmed when only requested. Use when the user wants to test an agent's extraction output, design an intake JSON schema, debug bad CRM records from a voice agent, or add a data quality gate to an n8n or webhook pipeline.
license: MIT
compatibility: Python 3.8+ standard library only (time zone check needs 3.9+). Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Call intake validator

Agents extract data from conversation, and conversation is messy: "two oh two, five five
five..." becomes a broken phone number, "next Tuesday" becomes a past date. Validate every
record before it creates a CRM contact or a booking.

## When to use

- Testing what a voice or chat agent extracted from transcripts
- Designing the intake schema for a new agent
- A CRM full of malformed phones, past dates or wrong statuses

## When not to use

- Reviewing the agent's prompt: `voice-agent-prompt-review`
- Duplicate webhook deliveries: `webhook-reliability-check`

## Workflow

1. Export sample records (JSON, JSON array or JSONL) from the agent or the webhook log.
2. Start from the default rules: `python3 scripts/intake_check.py --print-spec > spec.json`,
   then edit paths and enums to match the business. See [the schema notes](references/intake-schema.md).
3. Run `python3 scripts/intake_check.py records.jsonl --spec spec.json --json`.
4. Group problems by field. Fix the cause: prompt wording (ask to repeat numbers), tool
   schema (enum values), or normalisation code (convert to E.164 before saving).
5. Add the command to CI or as a validation step before the CRM write.

## Output

- Count of records and invalid records, problems per field, and the concrete fix for each group.
- Do not paste full customer records back into chat; quote the field and the bad value only.
