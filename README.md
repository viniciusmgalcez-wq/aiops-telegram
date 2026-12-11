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

## Setup rápido

1. Copie secrets de `~/Projects/_shared/.env` ou preencha `.env` a partir de `.env.example`.
2. `docker compose up --build`
3. Envie um POST de teste para `/webhooks/alert`.

Documentação de design e runbook em `docs/` (em construção).
