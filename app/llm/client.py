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


_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL | re.IGNORECASE)


def _extract_json(content: str) -> dict[str, Any]:
    content = content.strip()
    candidates: list[str] = [content]
    fence = _FENCE_RE.search(content)
    if fence:
        candidates.insert(0, fence.group(1))
    # Non-greedy object scan as last resort
    brace = re.search(r"\{.*\}", content, re.DOTALL)
    if brace:
        candidates.append(brace.group(0))

    last_error: Exception | None = None
    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except json.JSONDecodeError as exc:
            last_error = exc
            continue
        if isinstance(data, dict):
            return data
    raise DiagnosisParseError(
        f"LLM response did not contain a JSON object: {last_error}"
    )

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
        if response.status_code == 401:
            raise DiagnosisParseError(
                "OpenRouter 401 Unauthorized — confira OPENROUTER_API_KEY "
                "(chave real em https://openrouter.ai/keys; placeholders tipo sk-or-v1-... não funcionam)"
            )
        if response.status_code == 404:
            raise DiagnosisParseError(
                f"OpenRouter 404 — modelo indisponível ou URL errada "
                f"(model={settings.openrouter_model!r}, url={url}). "
                "Troque OPENROUTER_MODEL por um id ativo em https://openrouter.ai/models "
                "(ex.: nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free ou openrouter/free)."
            )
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
