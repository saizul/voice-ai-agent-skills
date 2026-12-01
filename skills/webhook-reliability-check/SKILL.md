---
name: webhook-reliability-check
description: Make webhook and event pipelines safe against duplicates, replays and partial failures. A script audits JSONL event logs for duplicate event IDs, identical payloads under different IDs, events processed more than once and out-of-order delivery, and plans bounded exponential backoff with jitter while classifying HTTP status codes as retryable or permanent. Use when the user sees duplicate CRM records, double confirmation emails, wants idempotency keys, a retry policy, a dead-letter queue, or is building voice agent, Stripe, HubSpot or n8n webhook handlers.
license: MIT
compatibility: Python 3.8+ standard library only. Reads local log files; offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Webhook reliability check

Duplicate records and double emails almost always come from at-least-once delivery meeting
a handler that is not idempotent. Measure the problem in the logs, then fix the design.

## When to use

- "Customers got two confirmation emails", "the CRM has the same contact three times"
- Designing retries, idempotency keys, an outbox or a dead-letter queue

## When not to use

- Validating field contents of each record: `call-intake-validator`

## Workflow

1. Export received events as JSONL with `event_id`, `received_at` and, if possible, `payload`.
   Optionally export processed side effects (CRM writes, emails) with the `event_id` they came from.
2. Run `python3 scripts/event_audit.py audit events.jsonl --processed writes.jsonl`.
3. If `processed_more_than_once` is not empty, the handler lacks idempotency: apply
   [the idempotency pattern](references/idempotency.md).
4. Plan retries: `python3 scripts/event_audit.py retry-plan --attempts 3 --base 30 --factor 4 --jitter --status 429 500 401`.
5. Write the changes as a short design: unique constraint, idempotency keys per side effect,
   ledger, retry policy, dead-letter alerting, and a replay test that sends one event three times.

## Output

- Audit numbers with the duplicate IDs, the retry table, and the concrete design changes.
- A test plan: replay the same event 3 times and expect one CRM record and one email.
