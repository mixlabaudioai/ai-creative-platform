"""Persistent, bounded conversation memory."""

from __future__ import annotations

import json
from pathlib import Path

from v1.ai.config import SETTINGS
from v1.ai.exceptions import ConversationStorageError
from v1.ai.logger import get_logger
from v1.ai.models import Message, MessageRole
from v1.ai.utils import atomic_json_write

logger = get_logger(__name__)


class Memory:
    """Store the latest conversation in JSON and save after every change."""

    def __init__(
        self,
        file_path: Path | str | None = None,
        max_history: int | None = None,
    ) -> None:
        self.max_history = max_history or SETTINGS.max_history
        self._uses_default_path = file_path is None
        self.file_path = Path(file_path) if file_path else SETTINGS.conversation_dir / "latest.json"
        self.messages: list[Message] = []
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self.load()

    def load(self) -> list[Message]:
        """Load valid entries, gracefully recovering from missing/corrupt JSON."""
        if not self.file_path.exists():
            if self._migrate_legacy_history():
                return self.messages.copy()
            self.messages = []
            self.save()
            logger.info("Created conversation file: %s", self.file_path)
            return self.messages
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                raw = json.load(file)
            entries = raw.get("messages", []) if isinstance(raw, dict) else raw
            if not isinstance(entries, list):
                raise ValueError("Conversation messages must be a list")
            self.messages = [message for item in entries if (message := Message.from_dict(item))]
            self._trim()
            logger.info("Loaded %d conversation messages", len(self.messages))
        except (OSError, json.JSONDecodeError, ValueError) as error:
            logger.error("Conversation history is invalid: %s", error)
            self.messages = []
            corrupt_path = self.file_path.with_suffix(".corrupt.json")
            try:
                if self.file_path.exists():
                    self.file_path.replace(corrupt_path)
                self.save()
            except OSError as storage_error:
                raise ConversationStorageError() from storage_error
        return self.messages.copy()

    def _migrate_legacy_history(self) -> bool:
        """Import pre-refactor history once, without overwriting a new history."""
        legacy_path = Path(__file__).parent / "conversations" / "latest.json"
        if not self._uses_default_path or not legacy_path.exists():
            return False
        try:
            with legacy_path.open("r", encoding="utf-8") as file:
                entries = json.load(file)
            if not isinstance(entries, list):
                return False
            self.messages = [message for item in entries if (message := Message.from_dict(item))]
            self._trim()
            self.save()
            logger.info("Migrated %d legacy conversation messages", len(self.messages))
            return True
        except (OSError, json.JSONDecodeError) as error:
            logger.warning("Unable to migrate legacy conversation history: %s", error)
            return False

    def save(self) -> None:
        """Persist the current message list atomically."""
        self._trim()
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            atomic_json_write(self.file_path, {"messages": [m.to_dict() for m in self.messages]})
            logger.info("Saved %d conversation messages", len(self.messages))
        except OSError as error:
            logger.error("Unable to save conversation: %s", error)
            raise ConversationStorageError() from error

    def clear(self) -> None:
        """Clear the active conversation and persist the empty state."""
        self.messages.clear()
        self.save()

    def add_user(self, content: str) -> Message:
        return self._add("user", content)

    def add_assistant(self, content: str) -> Message:
        return self._add("assistant", content)

    def _add(self, role: MessageRole, content: str) -> Message:
        text = content.strip()
        if not text:
            raise ValueError("A conversation message cannot be empty.")
        message = Message.create(role, text)
        self.messages.append(message)
        self.save()
        return message

    def get_messages(self) -> list[Message]:
        """Return an immutable-by-convention copy of the message sequence."""
        return self.messages.copy()

    def get_conversation(self) -> str:
        """Return history in a provider-neutral text representation."""
        return "\n".join(f"{item.role}: {item.content}" for item in self.messages)

    def _trim(self) -> None:
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history :]
