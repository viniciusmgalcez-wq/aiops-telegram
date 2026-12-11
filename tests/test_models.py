import pytest
from pydantic import ValidationError

from app.models import AlertPayload, Diagnosis


def test_alert_payload_docker_ok():
    a = AlertPayload.model_validate(
        {
            "source": "uptime-kuma",
            "service": "api-pagamentos",
            "severity": "critical",
            "message": "HTTP 502",
            "host": "prod-1",
            "log_source": {"type": "docker", "container": "api-pagamentos"},
        }
    )
    assert a.log_source.type == "docker"
    assert a.log_source.container == "api-pagamentos"


def test_alert_requires_log_source():
    with pytest.raises(ValidationError):
        AlertPayload.model_validate(
            {
                "source": "x",
                "service": "y",
                "severity": "critical",
                "message": "m",
            }
        )


def test_diagnosis_requires_commands():
    d = Diagnosis(causa="pool esgotado", impacto="502", comandos=["docker logs x"])
    assert len(d.comandos) >= 1
