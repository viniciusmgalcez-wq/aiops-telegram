"""LLM integration (OpenRouter)."""

from app.llm.client import DiagnosisParseError, diagnose

__all__ = ["DiagnosisParseError", "diagnose"]
