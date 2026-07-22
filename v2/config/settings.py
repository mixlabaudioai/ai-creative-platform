# v2/config/settings.py

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:

    APP_NAME = "AI Creative Assistant"

    AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini")

    GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "models/gemini-3.5-flash"
)

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-5.5-mini"
)
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

    OLLAMA_URL = os.getenv(
        "OLLAMA_URL",
        "http://localhost:11434"
    )

    MEMORY_FOLDER = "conversations"

    LOG_FOLDER = "logs"


settings = Settings()


