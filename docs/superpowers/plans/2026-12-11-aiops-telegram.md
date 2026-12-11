# Plano de Implementação de AIOps Telegram

> **Para trabalhadores agênticos:** SUB-SKILL REQUERIDA: Use superpowers-subagent-driven-development (recomendado) ou superpowers-executing-plans para implementar este plano tarefa por tarefa.

**Meta:** Entregar API FastAPI que diagnostica alertas via logs+OpenRouter e notifica no Telegram, com Docker Compose, docs/skills e Agent SDK operacional enxuto.

**Arquitetura:** Webhook valida alerta → coletor de logs → LLM estruturado → Telegram. Agent SDK só chama a API HTTP (health/teste/último diagnóstico).

**Stack:** Python 3.12, FastAPI, Uvicorn, httpx, Pydantic v2, uv, Docker Compose, OpenRouter, Telegram Bot API, Agent SDK (`@grok/agent-sdk`).

**Spec:** `docs/superpowers/specs/2026-12-11-aiops-telegram-design.md`

## Restrições Globais

- Python `>=3.12,<3.13`; empacotar com `uv` / `pyproject.toml`.
- Modelo default `nvidia/nemotron-nano-9b-v2:free`; override `OPENROUTER_MODEL`.
- Secrets só em `.env` (não versionar); copiar de `~/Projects/_shared/.env` quando existir.
- Mensagens Telegram em português; diagnóstico JSON validado por Pydantic.
- Agent SDK não reimplementa collectors/LLM; apenas HTTP contra a API.
- Não executar comandos sugeridos no host; não adicionar Discord/Slack/RAG nesta entrega.

## Foco de Revisão

- `log_source.type=docker` sem socket/container → coleta falha graciosa, diagnóstico ainda enviado.
- OpenRouter retorna texto não-JSON → parse/fallback com erro claro, sem crash 500 não tratado.
- Telegram 4xx/5xx → API reporta falha sem perder o diagnosis no body quando já obtido.
- Payload sem `log_source` → 422 de validação.
- `LOG_TAIL_LINES` / truncamento de prompt → logs longos não estouram contexto nem timeout absurdo.

## Mapa de arquivos

| Arquivo | Responsabilidade |
|---------|------------------|
| `app/models.py` | `AlertPayload`, `LogSource*`, `Diagnosis` |
| `app/config.py` | Settings via env |
| `app/collectors/base.py` | Protocolo `collect(alert) -> str` |
| `app/collectors/docker.py` | `docker logs --tail N` |
| `app/collectors/file.py` | tail de arquivo |
| `app/collectors/http.py` | GET URL de logs |
| `app/collectors/__init__.py` | factory por tipo |
| `app/llm/client.py` | OpenRouter chat + parse JSON |
| `app/llm/prompt.py` | montagem do prompt |
| `app/telegram/client.py` | `sendMessage` |
| `app/telegram/format.py` | template da mensagem |
| `app/state.py` | último diagnóstico em memória |
| `app/main.py` | FastAPI + rotas |
| `tests/**` | unitários com mocks |
| `Dockerfile`, `docker-compose.yml` | runtime |
| `agents/aiops-ops/**` | Agent SDK |
| `.cursor/skills/aiops-telegram/SKILL.md` | skill do projeto |
| `docs/runbook.md` | operação e demo |

---

### Tarefa 1: Modelos, config e validação do alerta

**Arquivos:**
- Criar: `pyproject.toml`, `app/__init__.py`, `app/models.py`, `app/config.py`
- Teste: `tests/test_models.py`

**Interfaces:**
- Consome: nada
- Produz: `AlertPayload`, `Diagnosis`, `Settings` (`get_settings()`), union `LogSource`

- [ ] **Passo 1: Escreva o teste falhando**

```python
import pytest
from pydantic import ValidationError
from app.models import AlertPayload, Diagnosis

def test_alert_payload_docker_ok():
    a = AlertPayload.model_validate({
        "source": "uptime-kuma",
        "service": "api-pagamentos",
        "severity": "critical",
        "message": "HTTP 502",
        "host": "prod-1",
        "log_source": {"type": "docker", "container": "api-pagamentos"},
    })
    assert a.log_source.type == "docker"
    assert a.log_source.container == "api-pagamentos"

def test_alert_requires_log_source():
    with pytest.raises(ValidationError):
        AlertPayload.model_validate({
            "source": "x", "service": "y", "severity": "critical", "message": "m",
        })

def test_diagnosis_requires_commands():
    d = Diagnosis(causa="pool esgotado", impacto="502", comandos=["docker logs x"])
    assert len(d.comandos) >= 1
```

- [ ] **Passo 2: Execute para verificar que falha**

Comando: `cd /home/vinicius/Documentos/Projetos/aiops-telegram && uv sync && uv run pytest tests/test_models.py -v`  
Esperado: FALHA (módulo/app inexistente)

- [ ] **Passo 3: Implemente modelos + Settings + pyproject**

`AlertPayload` com `severity: Literal["critical","warning","info"]`, discriminated union em `log_source`.  
`Diagnosis` com campos `causa`, `impacto`, `comandos: list[str]` (min 1).  
`Settings`: `openrouter_api_key`, `openrouter_base_url`, `openrouter_model`, `telegram_bot_token`, `telegram_chat_id`, `log_tail_lines: int = 200`.

- [ ] **Passo 4: Execute para verificar que passa**

Comando: `uv run pytest tests/test_models.py -v`  
Esperado: PASSOU

- [ ] **Passo 5: Commit**

```bash
git add pyproject.toml app/ tests/test_models.py
git commit -m "feat: add alert/diagnosis models and settings"
```

---

### Tarefa 2: Coletores de log

**Arquivos:**
- Criar: `app/collectors/base.py`, `docker.py`, `file.py`, `http.py`, `__init__.py`
- Teste: `tests/test_collectors.py`

**Interfaces:**
- Consome: `AlertPayload`, `Settings.log_tail_lines`
- Produz: `async def collect_logs(alert: AlertPayload, *, tail: int) -> str`  
  Falha de coletor → retorna string começando com `[collector_error]` (não levanta)

- [ ] **Passo 1: Escreva o teste falhando**

```python
import pytest
from pathlib import Path
from app.models import AlertPayload
from app.collectors import collect_logs

@pytest.mark.asyncio
async def test_file_collector_tail(tmp_path: Path):
    p = tmp_path / "app.log"
    p.write_text("\n".join(f"line {i}" for i in range(10)))
    alert = AlertPayload.model_validate({
        "source": "t", "service": "s", "severity": "info", "message": "m",
        "log_source": {"type": "file", "path": str(p)},
    })
    text = await collect_logs(alert, tail=3)
    assert "line 7" in text and "line 9" in text
    assert "line 0" not in text
```

- [ ] **Passo 2: Execute para verificar que falha**

Comando: `uv run pytest tests/test_collectors.py -v`  
Esperado: FALHA

- [ ] **Passo 3: Implemente os três coletores + factory**

Docker: `asyncio.create_subprocess_exec("docker", "logs", "--tail", str(tail), container)`.  
HTTP: `httpx.AsyncClient.get(url)`.  
File: ler e pegar últimas `tail` linhas.

- [ ] **Passo 4: Execute para verificar que passa**

Comando: `uv run pytest tests/test_collectors.py -v`  
Esperado: PASSOU

- [ ] **Passo 5: Commit**

```bash
git add app/collectors tests/test_collectors.py
git commit -m "feat: add docker/file/http log collectors"
```

---

### Tarefa 3: LLM OpenRouter + formatação Telegram

**Arquivos:**
- Criar: `app/llm/prompt.py`, `app/llm/client.py`, `app/telegram/format.py`, `app/telegram/client.py`
- Teste: `tests/test_llm.py`, `tests/test_telegram.py`

**Interfaces:**
- Consome: `AlertPayload`, `Diagnosis`, `Settings`
- Produz:
  - `build_prompt(alert, logs: str) -> list[dict]` (messages)
  - `async def diagnose(alert, logs: str, settings) -> Diagnosis`
  - `format_telegram_message(alert, diagnosis) -> str`
  - `async def send_telegram(text: str, settings) -> None`

- [ ] **Passo 1: Escreva os testes falhando**

```python
from app.models import AlertPayload, Diagnosis
from app.telegram.format import format_telegram_message

def test_format_contains_sections():
    alert = AlertPayload.model_validate({
        "source": "uptime-kuma", "service": "api", "severity": "critical",
        "message": "502", "log_source": {"type": "docker", "container": "api"},
    })
    d = Diagnosis(causa="DB pool", impacto="502", comandos=["docker logs api"])
    msg = format_telegram_message(alert, d)
    assert "Causa provável" in msg and "Impacto" in msg and "docker logs api" in msg
```

Para LLM: mock `httpx` / client interno retornando JSON válido → `Diagnosis`; resposta inválida → exception tipada `DiagnosisParseError`.

- [ ] **Passo 2: Execute para verificar que falha**

Comando: `uv run pytest tests/test_llm.py tests/test_telegram.py -v`  
Esperado: FALHA

- [ ] **Passo 3: Implemente prompt, client OpenRouter, format e send Telegram**

Prompt exige JSON `{"causa","impacto","comandos"}`. Truncar logs a ~12000 chars.  
OpenRouter: `POST {base}/chat/completions` com Bearer key.  
Telegram: `POST https://api.telegram.org/bot{token}/sendMessage`.

- [ ] **Passo 4: Execute para verificar que passa**

Comando: `uv run pytest tests/test_llm.py tests/test_telegram.py -v`  
Esperado: PASSOU

- [ ] **Passo 5: Commit**

```bash
git add app/llm app/telegram tests/test_llm.py tests/test_telegram.py
git commit -m "feat: add OpenRouter diagnosis and Telegram notify"
```

---

### Tarefa 4: FastAPI webhook + estado + health

**Arquivos:**
- Criar: `app/state.py`, `app/main.py`, `tests/test_webhook.py`

**Interfaces:**
- Consome: collectors, diagnose, send_telegram, Settings
- Produz:
  - `GET /health` → `{ "status": "ok" }`
  - `POST /webhooks/alert` → processa e retorna `{ "ok": true, "diagnosis": {...} }`
  - `GET /diagnostics/latest` → último ou 404
  - `set_last_diagnosis` / `get_last_diagnosis` em `app/state.py`

- [ ] **Passo 1: Escreva o teste falhando**

Usar `httpx.ASGITransport` + `AsyncClient` contra `app.main:app`. Mockar `collect_logs`, `diagnose`, `send_telegram`.

```python
@pytest.mark.asyncio
async def test_webhook_returns_diagnosis(monkeypatch):
    # monkeypatch collectors/llm/telegram
    # POST payload docker válido
    # assert 200 e diagnosis.causa
```

- [ ] **Passo 2: Execute para verificar que falha**

Comando: `uv run pytest tests/test_webhook.py -v`  
Esperado: FALHA

- [ ] **Passo 3: Implemente rotas e orquestração**

Ordem: collect → diagnose → set_last → format → send → response.  
Telegram falhou após diagnosis: status 502, body ainda com diagnosis.

- [ ] **Passo 4: Execute para verificar que passa**

Comando: `uv run pytest tests/ -v`  
Esperado: PASSOU

- [ ] **Passo 5: Commit**

```bash
git add app/main.py app/state.py tests/test_webhook.py
git commit -m "feat: add webhook, health, and latest diagnosis routes"
```

---

### Tarefa 5: Docker Compose e wiring de env

**Arquivos:**
- Criar: `Dockerfile`, `docker-compose.yml`, atualizar `.env.example`, `README.md`
- Teste: smoke de build (sem push de secrets)

**Interfaces:**
- Consome: app empacotada
- Produz: serviço `api` na porta `8080`, env file `.env`

- [ ] **Passo 1: Dockerfile + compose**

Multi-stage ou single com `uv sync --frozen` se houver lock; expor 8080; CMD uvicorn `app.main:app --host 0.0.0.0 --port 8080`.  
Compose: `env_file: .env`; volume opcional comentado para docker.sock.

- [ ] **Passo 2: Script de sync env**

Documentar no README: `cp ~/Projects/_shared/.env .env` (ou symlink). Não automatizar overwrite cego.

- [ ] **Passo 3: Build**

Comando: `docker compose build`  
Esperado: imagem ok

- [ ] **Passo 4: Commit**

```bash
git add Dockerfile docker-compose.yml .env.example README.md
git commit -m "chore: add Docker runtime and env wiring"
```

---

### Tarefa 6: Agent SDK operacional (`aiops-ops`)

**Arquivos:**
- Criar: `agents/aiops-ops/` via `npx @grok/agent-sdk@0.7.9 init` (ajustar path se init exigir), tools `health_check`, `send_test_alert`, `get_last_diagnosis`, smoke eval
- Base URL default `http://127.0.0.1:8080`

**Interfaces:**
- Consome: HTTP da API
- Produz: agent validável com `validate` + smoke eval listável

- [ ] **Passo 1: Scaffold**

`npx --yes "@grok/agent-sdk@0.7.9" init ./agents/aiops-ops --json` (se falhar por monorepo, init em cache e mover só `bot/` necessário — preferir pasta no repo).

- [ ] **Passo 2: Tools + instructions**

Três tools `execution: "server"`; instructions em PT-BR curtas.

- [ ] **Passo 3: Validate**

Comando: `npx --yes "@grok/agent-sdk@0.7.9" validate --dir ./agents/aiops-ops`  
Esperado: OK

- [ ] **Passo 4: Commit**

```bash
git add agents/aiops-ops
git commit -m "feat: add thin aiops-ops Agent SDK for API smoke tools"
```

---

### Tarefa 7: Skill Cursor + runbook

**Arquivos:**
- Criar: `.cursor/skills/aiops-telegram/SKILL.md`, `docs/runbook.md`
- Atualizar: `README.md` com links

**Interfaces:**
- Consome: design + rotas reais
- Produz: skill acionável + runbook (BotFather, curl, demo LinkedIn 1 parágrafo)

- [ ] **Passo 1: Escrever skill** (WHAT+WHEN, collectors, smoke curl, não expor secrets)
- [ ] **Passo 2: Escrever runbook**
- [ ] **Passo 3: Commit**

```bash
git add .cursor/skills/aiops-telegram/SKILL.md docs/runbook.md README.md
git commit -m "docs: add project skill and runbook"
```

---

### Tarefa 8: Verificação final

- [ ] `uv run pytest tests/ -v` — tudo verde
- [ ] `docker compose build` — ok
- [ ] Agent `validate` — ok
- [ ] Push `main` se rede/`gh` disponíveis
- [ ] Commit residual se houver

---

## Autorrevisão

1. **Cobertura:** webhook, collectors, LLM, Telegram, Compose, agent, skill/docs — cobertos.
2. **Passos:** cada tarefa tem teste → fail → impl → pass → commit.
3. **Tipos:** `AlertPayload` / `Diagnosis` / `Settings` estáveis desde T1.
4. **Foco de revisão:** falhas de collector/LLM/Telegram e validação — T2–T4.
5. **Proporção:** plano alinhado à spec sem transcrever implementação linha a linha.
