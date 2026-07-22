from config.settings import settings

from providers.gemini import GeminiProvider
from providers.openai import OpenAIProvider


class FallbackProvider:
    def chat(self, conversation: str, tools: list[str] | None = None):
        return {
            "type": "text",
            "content": "Jarvis is running in fallback mode. Configure an AI provider for live responses.",
        }


class ProviderManager:
    def __init__(self):
        provider = (settings.AI_PROVIDER or "gemini").lower()

        if provider == "gemini":
            self.provider = GeminiProvider()
        elif provider == "openai":
            self.provider = OpenAIProvider()
        else:
            self.provider = FallbackProvider()

    def chat(self, conversation: str, tools: list[str] | None = None):
        return self.provider.chat(conversation, tools=tools)
