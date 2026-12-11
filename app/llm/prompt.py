"""Prompt construction for incident diagnosis."""

from __future__ import annotations

from app.models import AlertPayload

MAX_LOG_CHARS = 12_000

SYSTEM_PROMPT = """\
Você é um engenheiro de SRE. Analise o alerta e os logs e responda APENAS com JSON válido:
{"causa":"...","impacto":"...","comandos":["...","..."]}
Regras:
- Escreva causa e impacto em português.
- comandos: 2 a 5 comandos shell seguros e concretos para investigar/mitigar (não destrutivos demais).
- Não invente serviços que não aparecem no alerta/logs.
- Sem markdown, sem texto fora do JSON.
"""


def truncate_logs(logs: str, limit: int = MAX_LOG_CHARS) -> str:
    if len(logs) <= limit:
        return logs
    return logs[-limit:]


def build_prompt(alert: AlertPayload, logs: str) -> list[dict[str, str]]:
    logs = truncate_logs(logs)
    user = (
        f"source={alert.source}\n"
        f"service={alert.service}\n"
        f"severity={alert.severity}\n"
        f"host={alert.host or 'n/a'}\n"
        f"message={alert.message}\n"
        f"log_source={alert.log_source.model_dump_json()}\n"
        f"--- logs ---\n{logs}\n"
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]
