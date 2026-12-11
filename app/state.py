"""In-memory store for the latest diagnosis (Agent SDK / debugging)."""

from __future__ import annotations

from dataclasses import dataclass
from threading import Lock

from app.models import AlertPayload, Diagnosis


@dataclass
class LatestDiagnosis:
    alert: AlertPayload
    diagnosis: Diagnosis
    logs_excerpt: str


_lock = Lock()
_latest: LatestDiagnosis | None = None


def set_last_diagnosis(
    alert: AlertPayload, diagnosis: Diagnosis, logs_excerpt: str
) -> None:
    global _latest
    with _lock:
        _latest = LatestDiagnosis(
            alert=alert, diagnosis=diagnosis, logs_excerpt=logs_excerpt[:2000]
        )


def get_last_diagnosis() -> LatestDiagnosis | None:
    with _lock:
        return _latest


def clear_last_diagnosis() -> None:
    global _latest
    with _lock:
        _latest = None
