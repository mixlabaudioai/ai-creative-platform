from config.settings import settings


class OpenAIProvider:
    def __init__(self):
        self.client = None
        self.model = settings.OPENAI_MODEL
        self.api_key = settings.OPENAI_API_KEY

        if self.api_key:
            try:
                from openai import OpenAI

                self.client = OpenAI(api_key=self.api_key)
            except Exception as exc:
                self.error = str(exc)
                self.client = None
        else:
            self.error = "No OpenAI API key configured."

    def chat(self, conversation: str, tools: list[str] | None = None):
        if not self.client:
            return {
                "type": "text",
                "content": "OpenAI provider is unavailable; using fallback response.",
            }

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": conversation}],
        )
        return {
            "type": "text",
            "content": response.choices[0].message.content,
        }