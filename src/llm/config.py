"""Explicit local configuration. Imports never load credentials."""
import os
from pathlib import Path

from dotenv import dotenv_values
from pydantic import BaseModel, ConfigDict, Field, SecretStr


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True, hide_input_in_errors=True)
    api_key: SecretStr | None = Field(default=None, exclude=True, repr=False)
    model: str = Field(default="offline", pattern=r"^[A-Za-z0-9_.:-]+$")
    max_tool_calls: int = Field(default=5, ge=1, le=5)
    max_output_tokens: int = Field(default=1200, ge=1, le=16384)

    @classmethod
    def from_env(cls):
        local = dotenv_values(Path(__file__).resolve().parents[2] / ".env", interpolate=False)

        def get(key, fallback):
            return os.getenv(key, local.get(key)) or fallback

        return cls(api_key=get("OPENAI_API_KEY", None), model=get("OPENAI_MODEL", "offline"),
                   max_tool_calls=get("LLM_MAX_TOOL_CALLS", 5),
                   max_output_tokens=get("LLM_MAX_OUTPUT_TOKENS", 1200))
