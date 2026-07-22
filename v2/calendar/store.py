from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class CalendarStore:
    """Local JSON event store for Jarvis life-planning views."""

    def __init__(self, file_path: str | None = None):
        self.path = Path(file_path or Path(__file__).resolve().parent / "calendar.json")
        self.data = self._load()

    def _load(self) -> dict[str, Any]:
        if self.path.exists():
            try:
                payload = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(payload, dict):
                    return payload
            except (OSError, json.JSONDecodeError):
                pass
        return {"events": []}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    def add_event(self, title: str, date: str, category: str = "personal") -> dict[str, str]:
        event = {"title": title.strip(), "date": date.strip(), "category": category.strip() or "personal"}
        self.data["events"].append(event)
        self.save()
        return event

    def remove_event(self, title: str) -> int:
        before = len(self.data["events"])
        self.data["events"] = [event for event in self.data["events"] if event.get("title", "").lower() != title.strip().lower()]
        if len(self.data["events"]) != before:
            self.save()
        return before - len(self.data["events"])

    def events(self) -> list[dict[str, Any]]:
        return list(self.data["events"])
