# Agent flow

```mermaid
flowchart TD
  S([start]) --> C[Calling agent: keypad menu, 2 silent / 3 wrong limit]
  C -->|1 confirm or 3 reschedule| D[Detail agent: safety rules, LLM extraction, RAG FAQ]
  C -->|2 cancel| V[Save call]
  C -->|no answer, wrong key, opted out| H[Human handoff]
  D -->|urgent, unclear, opt out, unknown question, model error| H
  D -->|clear| V
  H --> V
  V -->|more visits| C
  V -->|all called| X[Decision agent: keep, hold, release, move, waiting list]
  X --> R[Human review: interrupt] --> E([end])
```

State: `visits`, `index`, `current` (one call), `results`, `schedule`, `human_queue`.
