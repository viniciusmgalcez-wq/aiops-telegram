"""Collector protocol."""

from __future__ import annotations

from typing import Protocol

from app.models import AlertPayload


class LogCollector(Protocol):
    async def collect(self, alert: AlertPayload, *, tail: int) -> str: ...
