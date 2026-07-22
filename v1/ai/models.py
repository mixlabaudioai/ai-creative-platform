"""Typed domain models shared by the AI layer."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Literal

MessageRole = Literal["user", "assistant"]


@dataclass(frozen=True, slots=True)
class Message:
    """One persisted conversation message."""

    role: MessageRole
    content: str
    created_at: str

    @classmethod
    def create(cls, role: MessageRole, content: str) -> "Message":
        return cls(
            role=role,
            content=content,
            created_at=datetime.now(timezone.utc).isoformat(),
        )

    @classmethod
    def from_dict(cls, value: object) -> "Message | None":
        """Validate both the current and legacy on-disk message shapes."""
        if not isinstance(value, dict):
            return None
        role = value.get("role")
        content = value.get("content", value.get("text"))
        if role not in ("user", "assistant") or not isinstance(content, str):
            return None
        created_at = value.get("created_at")
        if not isinstance(created_at, str):
            created_at = datetime.now(timezone.utc).isoformat()
        return cls(role=role, content=content, created_at=created_at)

    def to_dict(self) -> dict[str, str]:
        return asdict(self)
