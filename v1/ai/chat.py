"""Conversation orchestration; UI and providers remain independent of it."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol

from google import genai
from google.genai import types

from v1.ai.config import Settings, get_settings
from v1.ai.exceptions import (
    AssistantError,
    ConfigurationError,
    ProviderError,
    ServiceUnavailableError,
)
from v1.ai.logger import get_logger
from v1.ai.memory import Memory
from v1.ai.models import Message
from v1.ai.prompts import SYSTEM_PROMPT

logger = get_logger(__name__)


class ChatProvider(Protocol):
    """Provider boundary that keeps the chat service testable and replaceable."""

    def generate(self, messages: list[Message]) -> str:
        """Generate one assistant response from conversation messages."""


class GeminiProvider:
    """Google Gemini implementation of the chat provider boundary."""

    def __init__(self, settings: Settings) -> None:
        if not settings.api_key:
            raise ConfigurationError()
        self._client = genai.Client(api_key=settings.api_key)
        self._model_name = settings.model_name
        self._temperature = settings.temperature

    def generate(self, messages: list[Message]) -> str:
        contents = "\n".join(f"{item.role.title()}: {item.content}" for item in messages)
        try:
            response = self._client.models.generate_content(
                model=self._model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=self._temperature,
                ),
            )
            text = getattr(response, "text", None)
            if not isinstance(text, str) or not text.strip():
                raise ProviderError("The provider returned an empty response.")
            return text.strip()
        except ProviderError:
            raise
        except Exception as error:
            status_code = getattr(error, "status_code", None) or getattr(error, "code", None)
            logger.exception("Gemini request failed")
            if status_code == 503 or "503" in str(error):
                raise ServiceUnavailableError() from error
            raise ProviderError() from error


ProviderFactory = Callable[[Settings], ChatProvider]


class ChatService:
    """Persist messages and obtain replies through one injected AI provider."""

    def __init__(
        self,
        memory: Memory | None = None,
        settings: Settings | None = None,
        provider_factory: ProviderFactory = GeminiProvider,
    ) -> None:
        self.settings = settings or get_settings()
        self.memory = memory or Memory(max_history=self.settings.max_history)
        self._provider_factory = provider_factory
        self._provider: ChatProvider | None = None

    def send(self, user_text: str) -> str:
        """Save a user message, generate a reply, and save the reply."""
        try:
            self.memory.add_user(user_text)
        except AssistantError as error:
            logger.warning("Unable to save user message: %s", type(error).__name__)
            return error.user_message
        try:
            response = self._get_provider().generate(self.memory.get_messages())
        except AssistantError as error:
            logger.warning("Conversation request failed: %s", type(error).__name__)
            response = error.user_message
        try:
            self.memory.add_assistant(response)
        except AssistantError as error:
            logger.warning("Unable to persist assistant response: %s", type(error).__name__)
            return error.user_message
        return response

    def clear(self) -> None:
        """Clear the active persisted conversation."""
        self.memory.clear()

    def _get_provider(self) -> ChatProvider:
        if self._provider is None:
            self._provider = self._provider_factory(self.settings)
        return self._provider
