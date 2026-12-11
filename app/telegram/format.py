"""Format diagnosis for Telegram."""

from __future__ import annotations

from app.models import AlertPayload, Diagnosis


def format_telegram_message(alert: AlertPayload, diagnosis: Diagnosis) -> str:
    host = alert.host or "n/a"
    commands = "\n".join(f"• `{cmd}`" for cmd in diagnosis.comandos)
    return (
        f"🚨 *[{alert.severity}]* `{alert.service}`\n"
        f"Fonte: {alert.source} | Host: {host}\n"
        f"Alerta: {alert.message}\n\n"
        f"*Causa provável:* {diagnosis.causa}\n"
        f"*Impacto:* {diagnosis.impacto}\n"
        f"*Comandos sugeridos:*\n{commands}"
    )
