from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app
from app.models import Diagnosis
from app.state import clear_last_diagnosis


@pytest.fixture(autouse=True)
def _reset_state():
    clear_last_diagnosis()
    get_settings.cache_clear()
    yield
    clear_last_diagnosis()
    get_settings.cache_clear()


def _payload() -> dict:
    return {
        "source": "uptime-kuma",
        "service": "api-pagamentos",
        "severity": "critical",
        "message": "HTTP 502 — healthcheck failed",
        "host": "prod-1",
        "log_source": {"type": "docker", "container": "api-pagamentos"},
    }


def test_health():
    client = TestClient(app)
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert "config" in body
    assert "model" in body["config"]


def test_webhook_returns_diagnosis(monkeypatch: pytest.MonkeyPatch):
    async def fake_collect(alert, *, tail: int) -> str:
        return "ERROR connection pool exhausted"

    async def fake_diagnose(alert, logs, settings):
        return Diagnosis(
            causa="pool de DB esgotado",
            impacto="healthcheck 502",
            comandos=["docker logs api-pagamentos --tail 100"],
        )

    async def fake_send(text: str, settings) -> None:
        assert "Causa provável" in text

    monkeypatch.setattr("app.main.collect_logs", fake_collect)
    monkeypatch.setattr("app.main.diagnose", fake_diagnose)
    monkeypatch.setattr("app.main.send_telegram", fake_send)
    monkeypatch.setattr(
        "app.main.get_settings",
        lambda: Settings(
            OPENROUTER_API_KEY="x",
            TELEGRAM_BOT_TOKEN="t",
            TELEGRAM_CHAT_ID="1",
        ),
    )

    client = TestClient(app)
    response = client.post("/webhooks/alert", json=_payload())
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["telegram_sent"] is True
    assert body["collector_error"] is False
    assert body["diagnosis"]["causa"] == "pool de DB esgotado"

    latest = client.get("/diagnostics/latest")
    assert latest.status_code == 200
    assert latest.json()["diagnosis"]["impacto"] == "healthcheck 502"


def test_webhook_telegram_failure_keeps_diagnosis(monkeypatch: pytest.MonkeyPatch):
    from app.telegram import TelegramError

    async def fake_collect(alert, *, tail: int) -> str:
        return "logs"

    async def fake_diagnose(alert, logs, settings):
        return Diagnosis(causa="c", impacto="i", comandos=["echo ok"])

    async def fake_send(text: str, settings) -> None:
        raise TelegramError("boom")

    monkeypatch.setattr("app.main.collect_logs", fake_collect)
    monkeypatch.setattr("app.main.diagnose", fake_diagnose)
    monkeypatch.setattr("app.main.send_telegram", fake_send)
    monkeypatch.setattr(
        "app.main.get_settings",
        lambda: Settings(OPENROUTER_API_KEY="x", TELEGRAM_BOT_TOKEN="t", TELEGRAM_CHAT_ID="1"),
    )

    client = TestClient(app)
    response = client.post("/webhooks/alert", json=_payload())
    assert response.status_code == 502
    body = response.json()
    assert body["ok"] is False
    assert body["diagnosis"]["causa"] == "c"


def test_webhook_requires_log_source():
    client = TestClient(app)
    bad = {
        "source": "x",
        "service": "y",
        "severity": "critical",
        "message": "m",
    }
    assert client.post("/webhooks/alert", json=bad).status_code == 422
