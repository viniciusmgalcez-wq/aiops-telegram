"""Format diagnosis for Telegram."""

from __future__ import annotations

from app.models import AlertPayload, Diagnosis

# Telegram Bot API hard limit for sendMessage text.
TELEGRAM_MAX_CHARS = 4096


def format_telegram_message(alert: AlertPayload, diagnosis: Diagnosis) -> str:
    host = alert.host or "n/a"
    commands = "\n".join(
        f"{i}. {cmd}" for i, cmd in enumerate(diagnosis.comandos, start=1)
    )
    msg = (
        f"🚨 [{alert.severity}] {alert.service}\n"
        f"Fonte: {alert.source} | Host: {host}\n"
        f"Alerta: {alert.message}\n"
        f"{'─' * 28}\n"
        f"Causa provável:\n{diagnosis.causa}\n\n"
        f"Impacto:\n{diagnosis.impacto}\n\n"
        f"Comandos sugeridos:\n{commands}"
    )
    if len(msg) <= TELEGRAM_MAX_CHARS:
        return msg
    return msg[: TELEGRAM_MAX_CHARS - 20].rstrip() + "\n…(truncado)"
