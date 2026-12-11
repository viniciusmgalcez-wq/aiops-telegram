from app.models import AlertPayload, Diagnosis
from app.telegram.format import format_telegram_message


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
    assert "docker logs api" in msg
    assert "api" in msg
