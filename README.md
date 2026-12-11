# aiops-telegram

Bot de diagnóstico de incidentes e logs (AIOps no Telegram).

Recebe alerta de falha → busca logs → IA diagnostica → envia no Telegram causa, impacto e comandos sugeridos.

## Stack

| Camada | Tecnologia |
|--------|------------|
| API | Python 3.12 + FastAPI + Uvicorn |
| IA | OpenRouter (Nemotron ou similar) |
| Alertas | Webhook HTTP `POST /webhooks/alert` |
| Notificação | Telegram Bot API |
| Runtime | Docker Compose |
| Ops agent | Agent SDK em `agents/aiops-ops/` (playground) |

## Setup rápido

```bash
# secrets (não commitados)
cp ~/Projects/_shared/.env .env
# ou: cp .env.example .env  e preencha as chaves

uv sync
uv run pytest
uv run uvicorn app.main:app --reload --port 8080
```

Docker:

```bash
docker compose up --build
```

Para `log_source.type=docker`, descomente o volume do docker.sock em `docker-compose.yml`.

## Endpoints

- `GET /health`
- `POST /webhooks/alert`
- `GET /diagnostics/latest`

## Documentação

- Design: [`docs/superpowers/specs/2026-12-11-aiops-telegram-design.md`](docs/superpowers/specs/2026-12-11-aiops-telegram-design.md)
- Plano: [`docs/superpowers/plans/2026-12-11-aiops-telegram.md`](docs/superpowers/plans/2026-12-11-aiops-telegram.md)
- Runbook: [`docs/runbook.md`](docs/runbook.md)
