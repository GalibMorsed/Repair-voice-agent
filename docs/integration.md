# Integration with an existing booking platform

```mermaid
flowchart LR
  B[Booking platform] -->|webhook visit.booked / visit.changed| API[Agent API]
  API --> Q[(Job queue)] --> W[LangGraph worker]
  W <-->|place call, speech to text| T[Twilio / Exotel]
  T -->|signed webhooks: keypress, speech, status| API
  W --> PG[(PostgreSQL)]
  W --> M[(MongoDB)]
  W -->|PATCH visit, POST ticket, via outbox| B
  W --> H[Human dashboard]
```

**APIs** (agent): `POST /webhooks/booking`, `POST /webhooks/telephony/{gather|status}`, `GET /schedule?date=`, `GET /handoffs`, `POST /handoffs/{id}/resolve`.
Booking platform (assumed): `GET /visits?date=`, `PATCH /visits/{id}`, `POST /tickets`.

**Webhooks:** verify the provider signature, store the event ID (unique) before processing, reply 2xx at once, process from the queue.

**Tables:** existing `customers, visits, technicians, waiting_list, call_responses, final_schedule`; to add for production: `webhook_events(event_id UNIQUE)`, `outbox(id, payload, sent_at)`, `handoffs(id, visit_id, priority, status)`.

| Failure | Handling |
|---|---|
| Call not answered / dropped | One retry, then human; slot stays held |
| Duplicate or late webhook | Ignored by event ID and call state |
| Model timeout or bad output | 2 retries, then human; safety regex still runs |
| Booking API down | Outbox retries with backoff; dead letter alerts a human |
| Two workers book one slot | Unique constraint rejects the second; re-plan |
| Database down | Stop placing calls; queue keeps the jobs |
| Customer opts out | Flag checked before every dial |
| Calling hours, consent | Call only in allowed hours, only consenting numbers |
