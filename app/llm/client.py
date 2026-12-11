"""OpenRouter client for structured diagnosis."""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

from app.config import Settings
from app.llm.prompt import build_prompt
from app.models import AlertPayload, Diagnosis


class DiagnosisParseError(ValueError):
    """Raised when the LLM response cannot be parsed into Diagnosis."""


_JSON_OBJECT_RE = re.compile(r"\{.*\}", re.DOTALL)


def _extract_json(content: str) -> dict[str, Any]:
    content = content.strip()
    try:
        data = json.loads(content)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass
    match = _JSON_OBJECT_RE.search(content)
    if not match:
        raise DiagnosisParseError("LLM response did not contain a JSON object")
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError as exc:
        raise DiagnosisParseError(f"invalid JSON in LLM response: {exc}") from exc
    if not isinstance(data, dict):
        raise DiagnosisParseError("LLM JSON was not an object")
    return data


async def diagnose(
    alert: AlertPayload,
    logs: str,
    settings: Settings,
    *,
    transport: httpx.BaseTransport | None = None,
) -> Diagnosis:
    if not settings.openrouter_api_key:
        raise DiagnosisParseError("OPENROUTER_API_KEY is not configured")

    messages = build_prompt(alert, logs)
    url = f"{settings.openrouter_base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/viniciusmgalcez-wq/aiops-telegram",
        "X-Title": "aiops-telegram",
    }
    body = {
        "model": settings.openrouter_model,
        "messages": messages,
        "temperature": 0.2,
    }

    async with httpx.AsyncClient(timeout=60.0, transport=transport) as client:
        response = await client.post(url, headers=headers, json=body)
        response.raise_for_status()
        payload = response.json()

    try:
        content = payload["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise DiagnosisParseError(f"unexpected OpenRouter payload: {exc}") from exc

    if not isinstance(content, str):
        raise DiagnosisParseError("LLM content is not a string")

    data = _extract_json(content)
    try:
        return Diagnosis.model_validate(data)
    except Exception as exc:  # pydantic ValidationError
        raise DiagnosisParseError(f"diagnosis schema mismatch: {exc}") from exc
