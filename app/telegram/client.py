"""Telegram Bot API sender."""

from __future__ import annotations

import httpx

from app.config import Settings


class TelegramError(RuntimeError):
    """Raised when Telegram sendMessage fails."""


async def send_telegram(
    text: str,
    settings: Settings,
    *,
    transport: httpx.BaseTransport | None = None,
) -> None:
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        raise TelegramError("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not configured")

    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    body = {
        "chat_id": settings.telegram_chat_id,
        "text": text,
        # Plain text: LLM/alert fields may contain _, *, `, [ that break Markdown.
        "disable_web_page_preview": True,
    }
    async with httpx.AsyncClient(timeout=30.0, transport=transport) as client:
        response = await client.post(url, json=body)
        if response.status_code >= 400:
            raise TelegramError(
                f"Telegram API {response.status_code}: {response.text[:500]}"
            )
        data = response.json()
        if not data.get("ok", False):
            raise TelegramError(f"Telegram API error: {data}")
