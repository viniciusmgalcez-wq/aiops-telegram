"""Log collectors factory."""

from __future__ import annotations

from app.collectors.docker import collect_docker_logs
from app.collectors.file import collect_file_logs
from app.collectors.http import collect_http_logs
from app.models import AlertPayload


async def collect_logs(alert: AlertPayload, *, tail: int) -> str:
    source_type = alert.log_source.type
    if source_type == "docker":
        return await collect_docker_logs(alert, tail=tail)
    if source_type == "file":
        return await collect_file_logs(alert, tail=tail)
    if source_type == "http":
        return await collect_http_logs(alert, tail=tail)
    return f"[collector_error] unsupported log_source type: {source_type}"
