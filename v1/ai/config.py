"""Configuration loading for AI Blender Assistant."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_DIR / ".env")


def _positive_int(name: str, default: int) -> int:
    try:
        return max(1, int(os.getenv(name, str(default))))
    except ValueError:
        return default


def _temperature() -> float:
    try:
        return min(2.0, max(0.0, float(os.getenv("TEMPERATURE", "0.7"))))
    except ValueError:
        return 0.7


@dataclass(frozen=True, slots=True)
class Settings:
    """Immutable runtime settings read from environment variables."""

    model_name: str
    max_history: int
    temperature: float
    api_key: str | None
    conversation_dir: Path


def get_settings() -> Settings:
    """Build validated settings without requiring an API key at startup."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip() or None
    directory = Path(os.getenv("CONVERSATION_DIR", str(PROJECT_DIR / "conversations")))
    if not directory.is_absolute():
        directory = PROJECT_DIR / directory
    return Settings(
        model_name=os.getenv("MODEL_NAME", "gemini-2.5-flash").strip(),
        max_history=_positive_int("MAX_HISTORY", 50),
        temperature=_temperature(),
        api_key=api_key,
        conversation_dir=directory.expanduser(),
    )


SETTINGS = get_settings()
MODEL_NAME = SETTINGS.model_name
MAX_HISTORY = SETTINGS.max_history
TEMPERATURE = SETTINGS.temperature
CONVERSATION_DIR = SETTINGS.conversation_dir
