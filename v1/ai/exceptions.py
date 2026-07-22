"""Application-specific exceptions with safe messages for the UI."""


class AssistantError(Exception):
    """Base exception for expected assistant failures."""

    user_message = "Something went wrong. Please try again."


class ConfigurationError(AssistantError):
    """Raised when required configuration is unavailable."""

    user_message = "No API key is configured. Add GEMINI_API_KEY to your .env file."


class ProviderError(AssistantError):
    """Raised when an AI provider cannot fulfill a request."""

    user_message = "The AI service is unavailable. Please try again shortly."


class ServiceUnavailableError(ProviderError):
    """Raised for temporary provider outages such as HTTP 503."""

    user_message = "The AI service is temporarily busy. Please retry in a moment."


class ConversationStorageError(AssistantError):
    """Raised for unrecoverable conversation storage failures."""

    user_message = "Conversation history could not be saved. Check folder permissions."
