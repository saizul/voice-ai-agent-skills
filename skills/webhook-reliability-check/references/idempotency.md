# Idempotent webhook processing

Providers deliver webhooks at least once. Expect the same event two or three times, late,
or out of order.

1. Persist the raw event first, keyed by the provider's event ID, with a unique constraint.
   A duplicate insert means "already seen": return 200 and stop.
2. Do side effects (CRM write, booking, email) from the stored event, each with its own
   idempotency key, for example `crm:<event_id>`, `email:confirmation:<booking_id>`.
3. Record every outbound side effect in a ledger table before or atomically with sending
   (a transactional outbox). Re-runs check the ledger.
4. Retry only transient failures (timeouts, 429, 5xx) with bounded exponential backoff and
   jitter; send permanent failures (400, 401, 403, 422) to a dead-letter queue and alert.
5. When the result of a call is unknown (timeout after sending), reconcile by reading the
   remote record (search by your external ID) before creating it again.

Never claim exactly-once delivery; aim for exactly-once effects through keys and ledgers.
