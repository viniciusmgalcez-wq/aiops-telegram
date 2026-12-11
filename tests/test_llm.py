import asyncio
import json

import httpx
import pytest

from app.config import Settings
from app.llm.client import DiagnosisParseError, diagnose
from app.models import AlertPayload


def _alert() -> AlertPayload:
    return AlertPayload.model_validate(
        {
            "source": "uptime-kuma",
            "service": "api",
            "severity": "critical",
            "message": "502",
            "log_source": {"type": "docker", "container": "api"},
        }
    )


def test_diagnose_parses_json(monkeypatch: pytest.MonkeyPatch):
    payload = {
        "choices": [
            {
                "message": {
                    "content": json.dumps(
                        {
                            "causa": "pool esgotado",
                            "impacto": "healthcheck 502",
                            "comandos": ["docker logs api", "docker restart api"],
                        }
                    )
                }
            }
        ]
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/chat/completions")
        return httpx.Response(200, json=payload)

    transport = httpx.MockTransport(handler)
    settings = Settings(
        OPENROUTER_API_KEY="test-key",
        OPENROUTER_BASE_URL="https://openrouter.ai/api/v1",
        OPENROUTER_MODEL="nvidia/nemotron-nano-9b-v2:free",
    )

    result = asyncio.run(
        diagnose(_alert(), "ERROR connection refused", settings, transport=transport)
    )
    assert result.causa == "pool esgotado"
    assert "docker logs api" in result.comandos


def test_diagnose_invalid_json_raises():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json={"choices": [{"message": {"content": "not-json"}}]}
        )

    transport = httpx.MockTransport(handler)
    settings = Settings(OPENROUTER_API_KEY="test-key")
    with pytest.raises(DiagnosisParseError):
        asyncio.run(diagnose(_alert(), "logs", settings, transport=transport))


def test_diagnose_parses_fenced_json():
    content = (
        "Aqui está o diagnóstico:\n```json\n"
        + json.dumps(
            {
                "causa": "timeout postgres",
                "impacto": "502",
                "comandos": ["ss -tlnp | grep 5432"],
            }
        )
        + "\n```\n"
    )

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json={"choices": [{"message": {"content": content}}]}
        )

    transport = httpx.MockTransport(handler)
    settings = Settings(OPENROUTER_API_KEY="test-key")
    result = asyncio.run(diagnose(_alert(), "logs", settings, transport=transport))
    assert result.causa == "timeout postgres"
