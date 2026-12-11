"""Collect logs from a local file (tail N lines)."""

from __future__ import annotations

import asyncio
from pathlib import Path

from app.models import AlertPayload, FileLogSource


def _tail_file(path: Path, tail: int) -> str:
    if not path.is_file():
        raise FileNotFoundError(path)
    # Efficient enough for MVP: read whole file and slice.
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return "\n".join(lines[-tail:])


async def collect_file_logs(alert: AlertPayload, *, tail: int) -> str:
    source = alert.log_source
    if not isinstance(source, FileLogSource):
        return "[collector_error] log_source is not file"
    try:
        return await asyncio.to_thread(_tail_file, Path(source.path), tail)
    except Exception as exc:  # noqa: BLE001
        return f"[collector_error] {exc}"
