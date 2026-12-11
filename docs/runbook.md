# Runbook — aiops-telegram

## Pré-requisitos

1. Bot no [@BotFather](https://t.me/BotFather) → `TELEGRAM_BOT_TOKEN`
2. `TELEGRAM_CHAT_ID` (via @userinfobot ou `getUpdates`)
3. `OPENROUTER_API_KEY` (e opcionalmente `OPENROUTER_MODEL`)
4. Docker (opcional) ou `uv` local

Secrets tipicamente em `~/Projects/_shared/.env`. No projeto:

```bash
cd /home/vinicius/Documentos/Projetos/aiops-telegram
# mapear chaves necessárias para .env (não commitar)
```

Se o shared tiver só `OPENROUTER_MODEL_FAST`, copie o valor para `OPENROUTER_MODEL`.

Modelo free default atual: `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`  
(`nvidia/nemotron-nano-9b-v2:free` foi delistado no OpenRouter e responde 404.)  
Alternativa estável: `openrouter/free`.

## Subir local

Se `uv` não for encontrado no terminal, use o binário completo ou o venv do projeto:

```bash
export PATH="$HOME/.local/bin:$PATH"   # uv costuma estar aqui
# ou: hash -r

uv sync
uv run uvicorn app.main:app --host 0.0.0.0 --port 8080

# fallback sem uv no PATH (venv já criado):
./.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Ou:

```bash
docker compose up --build
```

Para coletor `docker`, descomente o volume do socket em `docker-compose.yml`.

## Teste de alerta

Use `fixtures/sample-app.log` (file) para não depender do Docker socket:

```bash
curl -sS http://127.0.0.1:8080/webhooks/alert \
  -H 'content-type: application/json' \
  -d @- <<'JSON'
{
  "source": "uptime-kuma",
  "service": "api-pagamentos",
  "severity": "critical",
  "message": "HTTP 502 — healthcheck failed",
  "host": "prod-1",
  "log_source": { "type": "file", "path": "fixtures/sample-app.log" }
}
JSON
```

Confira o Telegram e `GET /diagnostics/latest`.

## Agent ops

```bash
cd agents/aiops-ops && npm install
AIOPS_API_BASE_URL=http://127.0.0.1:8080 npx @grok/agent-sdk@0.7.9 serve --dir . --mode single --dev
```

## Demo LinkedIn (roteiro curto)

Grave 20–30s: (1) `curl` do webhook no terminal, (2) corte para o celular com a mensagem já formatada (causa, impacto, comandos). Antes era alerta genérico; depois é diagnóstico acionável.
