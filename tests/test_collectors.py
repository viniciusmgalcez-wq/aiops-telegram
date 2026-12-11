import asyncio
from pathlib import Path

from app.collectors import collect_logs
from app.models import AlertPayload


def test_file_collector_tail(tmp_path: Path):
    p = tmp_path / "app.log"
    p.write_text("\n".join(f"line {i}" for i in range(10)))
    alert = AlertPayload.model_validate(
        {
            "source": "t",
            "service": "s",
            "severity": "info",
            "message": "m",
            "log_source": {"type": "file", "path": str(p)},
        }
    )
    text = asyncio.run(collect_logs(alert, tail=3))
    assert "line 7" in text and "line 9" in text
    assert "line 0" not in text


def test_file_collector_missing_path(tmp_path: Path):
    alert = AlertPayload.model_validate(
        {
            "source": "t",
            "service": "s",
            "severity": "info",
            "message": "m",
            "log_source": {"type": "file", "path": str(tmp_path / "missing.log")},
        }
    )
    text = asyncio.run(collect_logs(alert, tail=10))
    assert text.startswith("[collector_error]")
