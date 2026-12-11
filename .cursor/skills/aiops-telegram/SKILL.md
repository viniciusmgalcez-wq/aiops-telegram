---
name: aiops-telegram
description: >-
  Implements and extends the aiops-telegram FastAPI AIOps bot (webhook alert →
  log collectors → OpenRouter diagnosis → Telegram). Use when changing
  collectors, prompts, webhook routes, Docker Compose, or running smoke tests
  for this project.
---

# aiops-telegram

## Layout

- `app/main.py` — `/health`, `/webhooks/alert`, `/diagnostics/latest`
- `app/collectors/` — `docker` | `file` | `http`
- `app/llm/` — OpenRouter + prompt JSON
- `app/telegram/` — format + sendMessage
- `agents/aiops-ops/` — Agent SDK ops (HTTP only)

## Extending a collector

1. Add Pydantic variant in `app/models.py` (`LogSource` union).
2. Implement `collect_*` under `app/collectors/`.
3. Wire in `collect_logs` factory.
4. Add unit test in `tests/test_collectors.py`.
5. On failure, return string starting with `[collector_error]` (never raise to crash the webhook).

## Smoke webhook → Telegram

```bash
cp ~/Projects/_shared/.env .env   # or fill .env.example
# ensure OPENROUTER_MODEL is set (shared may only have OPENROUTER_MODEL_FAST)
uv sync
uv run uvicorn app.main:app --port 8080
```

```bash
curl -sS http://127.0.0.1:8080/webhooks/alert -H 'content-type: application/json' -d '{
  "source": "uptime-kuma",
  "service": "api-pagamentos",
  "severity": "critical",
  "message": "HTTP 502 — healthcheck failed",
  "host": "prod-1",
  "log_source": {
    "type": "file",
    "path": "fixtures/sample-app.log"
  }
}'
```

Expect Telegram with causa/impacto/comandos. Never print secrets from `.env`.

## Ops agent

See `agents/aiops-ops/README.md`. Tools call the same HTTP API; do not duplicate LLM/collectors there.

## Docs

- Design: `docs/superpowers/specs/2026-12-11-aiops-telegram-design.md`
- Runbook: `docs/runbook.md`
