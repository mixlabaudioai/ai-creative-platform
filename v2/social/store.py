from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class SocialStore:
    """Local presentation data for a future social integrations hub."""

    def __init__(self, file_path: str | None = None):
        self.path = Path(file_path or Path(__file__).resolve().parent / "social.json")
        self.data = self._load()

    def _load(self) -> dict[str, Any]:
        if self.path.exists():
            try:
                payload = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(payload, dict):
                    return payload
            except (OSError, json.JSONDecodeError):
                pass
        return {"accounts": [], "posts": [], "campaigns": [], "calendar": [], "analytics": {}}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    def add_post(self, platform: str, text: str, scheduled_for: str | None = None) -> None:
        self.data["posts"].append({"platform": platform, "text": text, "scheduled_for": scheduled_for})
        self.save()

    def summary(self) -> dict[str, Any]:
        return {key: list(value) if isinstance(value, list) else value for key, value in self.data.items()}
