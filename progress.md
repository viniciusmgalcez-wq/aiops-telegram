# Ledger — aiops-telegram

**Spec:** `docs/superpowers/specs/2026-12-11-aiops-telegram-design.md`  
**Plano:** `docs/superpowers/plans/2026-12-11-aiops-telegram.md`  
**Execução:** nativa (inline), branch `feat/mvp`

## Decisões

- Decisão: trabalhar em branch `feat/mvp` no checkout atual (sem worktree extra) — workspace já aponta para o repo; evita checkout paralelo. Custo: menos isolamento se houver mudanças paralelas.
- Decisão: Agent SDK em `agents/aiops-ops/` no mesmo repo — escopo plano 2 sem segundo repositório.

## Tarefas

- Tarefa 1: em progresso
