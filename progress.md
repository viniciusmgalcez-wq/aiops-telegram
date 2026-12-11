# Ledger — aiops-telegram

**Spec:** `docs/superpowers/specs/2026-12-11-aiops-telegram-design.md`  
**Plano:** `docs/superpowers/plans/2026-12-11-aiops-telegram.md`  
**Execução:** nativa (inline), branch `feat/mvp`

## Decisões

- Decisão: trabalhar em branch `feat/mvp` no checkout atual (sem worktree extra) — workspace já aponta para o repo; evita checkout paralelo. Custo: menos isolamento se houver mudanças paralelas.
- Decisão: Agent SDK em `agents/aiops-ops/` no mesmo repo — escopo plano 2 sem segundo repositório.
- Decisão: `uv sync --offline` com cache do sandbox Cursor — rede bloqueada no shell; pytest-asyncio removido (TestClient sync + asyncio.run).
- Decisão: Agent SDK hand-scaffolded (sem `npm install`/`validate` nesta sandbox) — usuário valida com rede. Custo: risco de drift vs template `init` até o primeiro validate.
- Decisão: Docker build não rodou (docker.sock indisponível na sandbox).

## Tarefas

- Tarefa 1: completa (models/settings)
- Tarefa 2: completa (collectors)
- Tarefa 3: completa (LLM/Telegram)
- Tarefa 4: completa (webhook)
- Tarefa 5: completa (Docker files; build não verificado aqui)
- Tarefa 6: completa (scaffold Agent SDK; validate pendente fora da sandbox)
- Tarefa 7: completa (skill + runbook)
- Tarefa 8: pytest local ok; docker/npm/rede pendentes no host do usuário
