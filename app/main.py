"""FastAPI entrypoint: health, webhook, latest diagnosis."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from app.collectors import collect_logs
from app.config import Settings, get_settings
from app.llm import DiagnosisParseError, diagnose
from app.models import AlertPayload, Diagnosis
from app.state import get_last_diagnosis, set_last_diagnosis
from app.telegram import TelegramError, format_telegram_message, send_telegram

app = FastAPI(
    title="aiops-telegram",
    version="0.1.0",
    description="Webhook de alerta → logs → diagnóstico LLM → Telegram.",
)


@app.get("/")
async def root() -> dict[str, object]:
    return {
        "service": "aiops-telegram",
        "docs": "/docs",
        "health": "/health",
        "webhook": "POST /webhooks/alert",
        "latest": "/diagnostics/latest",
    }


@app.get("/health")
async def health() -> dict[str, object]:
    settings = get_settings()
    return {
        "status": "ok",
        "config": {
            "openrouter_key": bool(settings.openrouter_api_key),
            "telegram_token": bool(settings.telegram_bot_token),
            "telegram_chat_id": bool(settings.telegram_chat_id),
            "model": settings.openrouter_model,
        },
    }


@app.get("/diagnostics/latest")
async def diagnostics_latest() -> dict:
    latest = get_last_diagnosis()
    if latest is None:
        raise HTTPException(status_code=404, detail="no diagnosis yet")
    return {
        "alert": latest.alert.model_dump(),
        "diagnosis": latest.diagnosis.model_dump(),
        "logs_excerpt": latest.logs_excerpt,
    }


@app.post("/webhooks/alert")
async def webhooks_alert(payload: AlertPayload) -> JSONResponse:
    settings: Settings = get_settings()
    logs = await collect_logs(payload, tail=settings.log_tail_lines)
    collector_error = logs.startswith("[collector_error]")

    try:
        diagnosis: Diagnosis = await diagnose(payload, logs, settings)
    except DiagnosisParseError as exc:
        raise HTTPException(status_code=502, detail=f"diagnosis failed: {exc}") from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"LLM error: {exc}") from exc

    set_last_diagnosis(payload, diagnosis, logs)
    message = format_telegram_message(payload, diagnosis)

    try:
        await send_telegram(message, settings)
    except TelegramError as exc:
        return JSONResponse(
            status_code=502,
            content={
                "ok": False,
                "telegram_sent": False,
                "collector_error": collector_error,
                "error": f"telegram failed: {exc}",
                "diagnosis": diagnosis.model_dump(),
            },
        )

    return JSONResponse(
        status_code=200,
        content={
            "ok": True,
            "telegram_sent": True,
            "collector_error": collector_error,
            "diagnosis": diagnosis.model_dump(),
        },
    )
