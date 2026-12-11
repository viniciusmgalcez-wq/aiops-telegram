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
    user = messages[1]["content"]
    assert "path=fixtures/sample-app.log" in user
    assert "não invente paths" in user
    assert "ERROR timeout" in user
