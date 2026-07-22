from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class FinanceStore:
    """Small local JSON store for the presentation-first Finance hub."""

    def __init__(self, file_path: str | None = None):
        self.path = Path(file_path or Path(__file__).resolve().parent / "finance.json")
        self.data = self._load()

    def _load(self) -> dict[str, Any]:
        if self.path.exists():
            try:
                payload = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(payload, dict):
                    return payload
            except (OSError, json.JSONDecodeError):
                pass
        return {"portfolio": [], "watchlist": [], "goals": [], "notes": []}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    def add_watchlist(self, symbol: str) -> bool:
        symbol = symbol.strip().upper()
        if not symbol or symbol in self.data["watchlist"]:
            return False
        self.data["watchlist"].append(symbol)
        self.save()
        return True

    def add_note(self, note: str) -> None:
        if note.strip():
            self.data["notes"].append(note.strip())
            self.save()

    def summary(self) -> dict[str, Any]:
        return {key: list(value) if isinstance(value, list) else value for key, value in self.data.items()}
