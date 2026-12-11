from app.models import AlertPayload, Diagnosis
from app.telegram.format import TELEGRAM_MAX_CHARS, format_telegram_message


def test_format_contains_sections():
    alert = AlertPayload.model_validate(
        {
            "source": "uptime-kuma",
            "service": "api",
            "severity": "critical",
            "message": "502",
            "log_source": {"type": "docker", "container": "api"},
        }
    )
    d = Diagnosis(causa="DB pool", impacto="502", comandos=["docker logs api"])
    msg = format_telegram_message(alert, d)
    assert "Causa provável" in msg
    assert "Impacto" in msg
    assert "1. docker logs api" in msg
    assert "api" in msg


def test_format_truncates_very_long_message():
    alert = AlertPayload.model_validate(
        {
            "source": "t",
            "service": "s",
            "severity": "info",
            "message": "m",
            "log_source": {"type": "file", "path": "/tmp/x.log"},
        }
    )
    huge = "x" * 5000
    d = Diagnosis(causa=huge, impacto=huge, comandos=[huge, huge, huge])
    msg = format_telegram_message(alert, d)
    assert len(msg) <= TELEGRAM_MAX_CHARS
    assert msg.endswith("…(truncado)")
