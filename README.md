# aiops-telegram

Bot de diagnóstico de incidentes e logs (AIOps no Telegram).

**Alerta genérico → logs → LLM → causa, impacto e comandos no celular.**

## Stack

| Camada | Tecnologia |
|--------|------------|
| API | Python 3.12 + FastAPI + Uvicorn |
| IA | OpenRouter (Nemotron free atual) |
| Alertas | `POST /webhooks/alert` |
| Notificação | Telegram Bot API |
| Runtime | Docker Compose ou venv local |
| Ops agent | `agents/aiops-ops/` (Agent SDK) |

## Setup

```bash
# secrets
cp .env.example .env
# preencha OPENROUTER_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
# modelo default: nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free

export PATH="$HOME/.local/bin:$PATH"   # se usar uv
uv sync
uv run pytest

# ou use o venv já criado:
./.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Docker: `docker compose up --build`  
Para `log_source.type=docker`, descomente o socket em `docker-compose.yml`.

## Demo (smoke)

```bash
curl -sS http://127.0.0.1:8080/health

curl -sS http://127.0.0.1:8080/webhooks/alert \
  -H 'content-type: application/json' \
  -d '{
    "source": "uptime-kuma",
    "service": "api-pagamentos",
    "severity": "critical",
    "message": "HTTP 502 — healthcheck failed",
    "host": "prod-1",
    "log_source": { "type": "file", "path": "fixtures/sample-app.log" }
  }'
```

Esperado: `"ok": true`, `"telegram_sent": true`, e mensagem no Telegram.

## Endpoints

| Método | Path | Descrição |
|--------|------|-----------|
| GET | `/` | Índice do serviço |
| GET | `/health` | Status + flags de config (sem secrets) |
| GET | `/docs` | OpenAPI interativo |
| POST | `/webhooks/alert` | Diagnóstico + Telegram |
| GET | `/diagnostics/latest` | Último diagnóstico em memória |

## Docs

- [Runbook](docs/runbook.md) — BotFather, chat id, demo LinkedIn
- [Design](docs/superpowers/specs/2026-12-11-aiops-telegram-design.md)
- [Plano](docs/superpowers/plans/2026-12-11-aiops-telegram.md)
- Skill Cursor: `.cursor/skills/aiops-telegram/`
