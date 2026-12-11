# Design: AIOps Telegram — Diagnóstico de Incidentes

**Data:** 2026-12-11  
**Abordagem:** Plano 2 — produto FastAPI + Agent SDK operacional enxuto  
**Status:** aprovado na conversa (continuar no escopo do brief)

## Intenção

Transformar alerta genérico (webhook) em diagnóstico acionável no Telegram: causa provável, impacto e comandos sugeridos, com logs reais do serviço afetado e um LLM via OpenRouter.

## Metas

- Receber `POST /webhooks/alert` com payload tipado (serviço, severidade, `log_source`).
- Coletar últimas N linhas de log (`docker` | `file` | `http`).
- Chamar OpenRouter (modelo free/configurável) e obter diagnóstico JSON estruturado.
- Enviar mensagem formatada ao Telegram (`TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`).
- Subir com Docker Compose; secrets via `.env` (fonte: `~/Projects/_shared/.env`).
- Entregar docs de operação + skills Cursor do projeto.
- Agent SDK fino só para operar/testar o pipeline (health, alerta de teste, último diagnóstico) — não substitui a API.

## Não-metas

- Dashboard web, auth de usuários, multi-tenant.
- Executar automaticamente os comandos sugeridos no host.
- Integrações além de Telegram (Discord/Slack) nesta entrega.
- RAG, vector DB, histórico longo de incidentes.
- Substituir Prometheus/Uptime Kuma — só consumir o webhook.

## Anti-metas

- Agent SDK como runtime principal do alerta (o caminho quente é FastAPI síncrono/async).
- Coletores que exigem credenciais cloud complexas (AWS CloudWatch etc.) no MVP.
- Prompt aberto sem schema JSON (deve validar com Pydantic).

## Restrições

- Python 3.12, FastAPI, Uvicorn, `uv`/`pyproject.toml`.
- Modelo default: `nvidia/nemotron-nano-9b-v2:free` (override por env).
- Container da API precisa acessar Docker socket **somente** se `log_source.type=docker` (documentar risco; default compose com socket opcional/read-only).
- Nunca commitar `.env`; `.env.example` sem segredos.
- Resposta Telegram em português (causa/impacto/comandos).

## Arquitetura

```
Monitor (Prometheus/Uptime/CI)
        │ POST JSON
        ▼
FastAPI  /webhooks/alert ──► validate (Pydantic)
        │
        ├── collectors (docker | file | http) ──► log text
        ├── llm/openrouter ──► Diagnosis (causa, impacto, comandos[])
        └── telegram ──► sendMessage
                │
                ▼
           Celular (Telegram)

Agent SDK (opcional, playground/local)
  tools: health_check, send_test_alert, get_last_diagnosis
  → chama a API HTTP local; não duplica collectors/LLM
```

### Fluxo do webhook

1. Validar body (`AlertPayload`).
2. Resolver coletor por `log_source.type`.
3. Coletar até `LOG_TAIL_LINES` (default 200); se falhar, seguir com log vazio e nota no diagnóstico.
4. Montar prompt (alerta + logs truncados) → OpenRouter com `response_format` JSON / parse robusto.
5. Validar `Diagnosis` (Pydantic).
6. Formatar e enviar Telegram; retornar `202`/`200` com `{ ok, diagnosis }` (Telegram falhou → 502 com diagnosis ainda no body quando possível).

### Payload de entrada

```json
{
  "source": "uptime-kuma",
  "service": "api-pagamentos",
  "severity": "critical",
  "message": "HTTP 502 — healthcheck failed",
  "host": "prod-1",
  "log_source": { "type": "docker", "container": "api-pagamentos" }
}
```

`log_source` variantes:

| type | campos |
|------|--------|
| `docker` | `container` (obrigatório) |
| `file` | `path` |
| `http` | `url`, headers opcionais |

### Saída Telegram (template)

```
🚨 [severity] service
Fonte: source | Host: host

Causa provável: …
Impacto: …
Comandos sugeridos:
• cmd1
• cmd2
```

## Agent SDK (escopo fechado)

- Slug: `aiops-ops` dentro de `agents/aiops-ops/` (ou raiz `aiops-ops/` se o init exigir fora do monorepo — preferir `agents/aiops-ops` no mesmo repo).
- Tools server-side: `health_check`, `send_test_alert`, `get_last_diagnosis`.
- Sem canais Slack/Teams nesta entrega; playground + HTTP.
- Um smoke eval cobrindo `health_check`.

## Skills / docs do projeto

- `.cursor/skills/aiops-telegram/SKILL.md` — estender collectors, prompt, smoke webhook→Telegram.
- `docs/runbook.md` — BotFather, chat id, Compose, curl de teste, demo LinkedIn (1 parágrafo).
- Este design + plano em `docs/superpowers/`.

## O que fica para o construtor

- Layout exato de pacotes sob `app/`.
- Cliente HTTP (httpx) e timeouts.
- Estratégia de truncar logs no prompt (~12k chars).
- Persistência mínima em memória do último diagnóstico (para a tool do agent).
- Testes unitários com mocks (OpenRouter, Telegram, docker CLI).
