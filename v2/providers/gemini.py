from config.settings import settings
from providers.base import AIProvider


class GeminiProvider(AIProvider):
    def __init__(self):
        self.client = None
        self.system_prompt = "You are Jarvis, the AI Creative Assistant. Always answer professionally."

        if settings.GEMINI_API_KEY:
            try:
                from google import genai

                self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
            except Exception as exc:
                self.error = str(exc)
                self.client = None
        else:
            self.error = "No Gemini API key configured."

    def chat(self, conversation: str, tools: list[str] | None = None):
        if not self.client:
            return {
                "type": "text",
                "content": "Gemini provider is unavailable; using fallback response.",
            }

        response = self.client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=f"{self.system_prompt}\n\nConversation:\n{conversation}",
        )
        return {"type": "text", "content": response.text}