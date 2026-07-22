from providers.manager import ProviderManager


class LLM:
    """Thin wrapper around the configured provider with a consistent response format."""

    def __init__(self):
        self.provider = ProviderManager()

    def chat(self, conversation: str, tools: list[str] | None = None):
        try:
            response = self.provider.chat(conversation, tools=tools)
            if isinstance(response, dict) and "type" in response:
                return response
            return {"type": "text", "content": str(response)}
        except Exception as exc:
            return {"type": "error", "content": str(exc)}
        