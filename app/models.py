"""Pydantic models for alerts and structured diagnoses."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter


class DockerLogSource(BaseModel):
    type: Literal["docker"]
    container: str = Field(min_length=1)


class FileLogSource(BaseModel):
    type: Literal["file"]
    path: str = Field(min_length=1)


class HttpLogSource(BaseModel):
    type: Literal["http"]
    url: str = Field(min_length=1)
    headers: dict[str, str] | None = None


LogSource = Annotated[
    DockerLogSource | FileLogSource | HttpLogSource,
    Field(discriminator="type"),
]


class AlertPayload(BaseModel):
    source: str = Field(min_length=1)
    service: str = Field(min_length=1)
    severity: Literal["critical", "warning", "info"]
    message: str = Field(min_length=1)
    host: str | None = None
    log_source: LogSource


class Diagnosis(BaseModel):
    causa: str = Field(min_length=1)
    impacto: str = Field(min_length=1)
    comandos: list[str] = Field(min_length=1)


# Helps OpenAPI / adapters when needed
log_source_adapter: TypeAdapter[LogSource] = TypeAdapter(LogSource)
