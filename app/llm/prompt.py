"""Prompt construction for incident diagnosis."""

from __future__ import annotations

from app.models import AlertPayload

MAX_LOG_CHARS = 12_000

SYSTEM_PROMPT = """\
Você é um engenheiro de SRE sênior. Analise o alerta e os logs e responda APENAS com JSON válido:
{"causa":"...","impacto":"...","comandos":["...","..."]}

Regras:
- causa e impacto em português, objetivos, 1–2 frases cada (sem enrolação).
- comandos: exatamente 3 sugestões shell, na ordem investigar → confirmar → mitigar leve.
- Comandos devem ser seguros (leitura/diagnóstico primeiro). Evite rm, drop, force push, kill -9.
- NÃO invente caminhos de arquivo, containers, units systemd ou hosts que não apareçam no alerta/log_source/logs.
- Adapte os comandos ao log_source.type:
  - docker: investigar com docker logs/inspect; mitigar leve só com docker restart <container> (o nome do log_source).
  - file: investigar/confirmar com tail/grep no path informado; mitigar leve SEM systemctl/service/docker inventados — use checagens no host real (ex.: ss/curl no health se a porta aparecer nos logs, ou journalctl só se o unit for explícito nos logs).
  - http: use curl -sS no url informado; mitigação leve = repetir o GET e inspecionar status/body.
- Proibido sugerir systemctl/service restart a menos que o nome da unit apareça explicitamente nos logs.
- Se os logs começarem com [collector_error], diga isso na causa e sugira como destravar a coleta.
- Sem markdown, sem texto fora do JSON.
"""


def truncate_logs(logs: str, limit: int = MAX_LOG_CHARS) -> str:
    if len(logs) <= limit:
        return logs
    return logs[-limit:]


def build_prompt(alert: AlertPayload, logs: str) -> list[dict[str, str]]:
    logs = truncate_logs(logs)
    source = alert.log_source
    if source.type == "docker":
        source_hint = (
            f"Coletor docker — container={source.container}. "
            "Prefira docker logs/inspect/stats nesse container."
        )
    elif source.type == "file":
        source_hint = (
            f"Coletor file — path={source.path}. "
            "Prefira tail/grep/less nesse path; não invente paths em /app/logs; "
            "não sugira systemctl/docker restart — mitigue com checagem de saúde/rede."
        )
    else:
        source_hint = (
            f"Coletor http — url={source.url}. Prefira curl -sS nesse url."
        )

    user = (
        f"source={alert.source}\n"
        f"service={alert.service}\n"
        f"severity={alert.severity}\n"
        f"host={alert.host or 'n/a'}\n"
        f"message={alert.message}\n"
        f"log_source={alert.log_source.model_dump_json()}\n"
        f"hint={source_hint}\n"
        f"--- logs ---\n{logs}\n"
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]
