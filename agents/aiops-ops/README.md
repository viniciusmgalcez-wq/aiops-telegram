# aiops-ops (Agent SDK)

Agente operacional enxuto para a API FastAPI deste repositório.

## Tools

| Tool | Efeito |
|------|--------|
| `health_check` | `GET /health` |
| `send_test_alert` | `POST /webhooks/alert` |
| `get_last_diagnosis` | `GET /diagnostics/latest` |

Base URL: `AIOPS_API_BASE_URL` (default `http://127.0.0.1:8080`).

## Setup

```bash
cd agents/aiops-ops
npm install
npx @grok/agent-sdk@0.7.9 validate --dir .
# com a API no ar:
AIOPS_API_BASE_URL=http://127.0.0.1:8080 npx @grok/agent-sdk@0.7.9 serve --dir . --mode single --dev
```

`hosting.egressDomains` não lista loopback (o schema do SDK exige hostname estilo `api.example.com`). Em local as tools usam `AIOPS_API_BASE_URL` direto.
