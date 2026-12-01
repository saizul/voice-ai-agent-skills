# Call intake schema

A flat, predictable record makes CRM mapping and testing easy. Suggested shape:

```json
{
  "event_id": "evt_demo_001",
  "call_id": "call_demo_001",
  "tenant_id": "demo_tenant",
  "customer": {"first_name": "", "last_name": "", "phone": "+12025550142", "email": "", "zip_code": "77001"},
  "service": {"category": "AC Repair", "issue": "", "urgency": "High"},
  "booking": {"preferred_date": "2026-12-02", "preferred_time": "Morning", "timezone": "America/Chicago", "status": "Requested"},
  "human_escalation": false,
  "call_outcome": "Booking Requested"
}
```

Rules worth enforcing:
- Phone numbers in E.164 so the CRM and SMS tools agree.
- Dates in ISO format with an IANA time zone next to them.
- `status` starts as `Requested`; only a confirmed calendar or dispatch step may set `Confirmed`.
- Emergencies always set `human_escalation: true`.

Write a custom spec with `--print-spec > spec.json` and edit the paths, enums and postal
country (US, UK, CA, BD).
