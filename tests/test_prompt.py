from app.llm.prompt import build_prompt
from app.models import AlertPayload


def test_prompt_includes_file_hint():
    alert = AlertPayload.model_validate(
        {
            "source": "t",
            "service": "api",
            "severity": "critical",
            "message": "502",
            "log_source": {"type": "file", "path": "fixtures/sample-app.log"},
        }
    )
    messages = build_prompt(alert, "ERROR timeout")
    system = messages[0]["content"]
    user = messages[1]["content"]
    assert "path=fixtures/sample-app.log" in user
    assert "não invente paths" in user
    assert "ERROR timeout" in user
    assert "Proibido em qualquer caso" in system
    assert "pkill" in system
    assert "Proibido sugerir systemctl" in system
    assert "não sugira systemctl/docker/pkill/kill" in user


def test_prompt_docker_allows_restart_hint():
    alert = AlertPayload.model_validate(
        {
            "source": "t",
            "service": "api",
            "severity": "critical",
            "message": "502",
            "log_source": {"type": "docker", "container": "api-pagamentos"},
        }
    )
    user = build_prompt(alert, "ERROR")[1]["content"]
    assert "container=api-pagamentos" in user
    assert "docker logs/inspect/stats" in user
