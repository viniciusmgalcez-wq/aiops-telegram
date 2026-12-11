"""Collect logs from an HTTP endpoint."""

from __future__ import annotations

import httpx

from app.models import AlertPayload, HttpLogSource


async def collect_http_logs(alert: AlertPayload, *, tail: int) -> str:
    source = alert.log_source
    if not isinstance(source, HttpLogSource):
        return "[collector_error] log_source is not http"
    headers = source.headers or {}
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.get(source.url, headers=headers)
            response.raise_for_status()
            lines = response.text.splitlines()
            return "\n".join(lines[-tail:])
    except Exception as exc:  # noqa: BLE001
        return f"[collector_error] {exc}"
