"""Collect logs via `docker logs`."""

from __future__ import annotations

import asyncio

from app.models import AlertPayload, DockerLogSource


async def collect_docker_logs(alert: AlertPayload, *, tail: int) -> str:
    source = alert.log_source
    if not isinstance(source, DockerLogSource):
        return "[collector_error] log_source is not docker"
    try:
        proc = await asyncio.create_subprocess_exec(
            "docker",
            "logs",
            "--tail",
            str(tail),
            source.container,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=30)
        text = stdout.decode("utf-8", errors="replace").strip()
        if proc.returncode != 0 and not text:
            return f"[collector_error] docker logs failed (exit {proc.returncode})"
        if proc.returncode != 0:
            return f"[collector_error] docker logs exit {proc.returncode}\n{text}"
        return text or "[collector_error] docker logs returned empty output"
    except FileNotFoundError:
        return "[collector_error] docker binary not found"
    except TimeoutError:
        return f"[collector_error] docker logs timed out for {source.container}"
    except Exception as exc:  # noqa: BLE001 — surface as collector error
        return f"[collector_error] {exc}"
