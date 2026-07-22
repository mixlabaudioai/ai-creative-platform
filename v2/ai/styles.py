from __future__ import annotations

from typing import Any


class StyleLibrary:
    """Define reusable visual styles for creative scene generation."""

    STYLES: dict[str, dict[str, Any]] = {
        "cyberpunk": {
            "materials": ["metal", "glass", "neon"],
            "colors": ["#00aaff", "#ff0055", "#111111"],
            "lighting": ["blue neon", "red accent lights"],
            "camera_style": "wide cinematic",
        },
        "sci-fi": {
            "materials": ["metal", "glass", "holographic"],
            "colors": ["#7dd3fc", "#1e293b", "#f8fafc"],
            "lighting": ["cool white rim light", "ambient glow"],
            "camera_style": "hero shot",
        },
        "medieval": {
            "materials": ["wood", "stone", "fabric"],
            "colors": ["#8b5a2b", "#4b5563", "#f5f5dc"],
            "lighting": ["warm candlelight", "soft torch glow"],
            "camera_style": "dramatic low angle",
        },
        "modern": {
            "materials": ["concrete", "steel", "glass"],
            "colors": ["#f8fafc", "#64748b", "#1f2937"],
            "lighting": ["soft daylight", "neutral fill light"],
            "camera_style": "clean editorial",
        },
        "industrial": {
            "materials": ["metal", "concrete", "rust"],
            "colors": ["#4b5563", "#111827", "#d97706"],
            "lighting": ["harsh industrial light", "cool spill"],
            "camera_style": "gritty wide shot",
        },
        "minimalist": {
            "materials": ["white plaster", "oak", "linen"],
            "colors": ["#f9fafb", "#e5e7eb", "#111827"],
            "lighting": ["soft key light", "diffused fill"],
            "camera_style": "minimal composition",
        },
    }

    def get_style(self, name: str) -> dict[str, Any] | None:
        return self.STYLES.get(name.lower())

    def detect_style(self, prompt: str) -> str:
        text = (prompt or "").lower()
        if "cyberpunk" in text or "futuristic" in text:
            return "cyberpunk"
        if "sci-fi" in text or "command center" in text:
            return "sci-fi"
        if "medieval" in text or "castle" in text or "king" in text:
            return "medieval"
        if "industrial" in text or "factory" in text:
            return "industrial"
        if "minimal" in text or "clean" in text:
            return "minimalist"
        return "modern"
