from __future__ import annotations

from typing import Any


class VisionInterface:
    """A lightweight scaffold for future vision-based scene analysis."""

    def __init__(self, provider: Any | None = None):
        self.provider = provider

    def analyze_reference(self, image_path: str | None = None, prompt: str | None = None) -> dict[str, Any]:
        return {
            "image_path": image_path,
            "prompt": prompt,
            "summary": "Reference analysis placeholder. Hook in an image model later.",
            "objects": [],
            "style_hints": [],
            "composition_hints": [],
        }
