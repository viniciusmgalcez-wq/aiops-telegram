"""Application settings loaded from environment variables."""

import os
from functools import lru_cache

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openrouter_api_key: str = Field(default="", alias="OPENROUTER_API_KEY")
    openrouter_base_url: str = Field(
        default="https://openrouter.ai/api/v1",
        alias="OPENROUTER_BASE_URL",
    )
    openrouter_model: str = Field(
        # nano-9b-v2:free was delisted on OpenRouter (404); use a current free Nemotron.
        default="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
        alias="OPENROUTER_MODEL",
    )
    openrouter_model_fast: str = Field(default="", alias="OPENROUTER_MODEL_FAST")
    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: str = Field(default="", alias="TELEGRAM_CHAT_ID")
    log_tail_lines: int = Field(default=200, alias="LOG_TAIL_LINES", ge=1, le=5000)

    @model_validator(mode="after")
    def _fallback_model_from_fast(self) -> "Settings":
        # Shared env often only defines OPENROUTER_MODEL_FAST.
        default_models = {
            "nvidia/nemotron-nano-9b-v2:free",  # legacy delisted
            "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
        }
        if (
            self.openrouter_model_fast
            and self.openrouter_model in default_models
            and not os.environ.get("OPENROUTER_MODEL")
        ):
            self.openrouter_model = self.openrouter_model_fast
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
