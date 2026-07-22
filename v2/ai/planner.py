from __future__ import annotations

import re
from typing import Any


class ScenePlanner:
    """Convert a high-level creative request into a structured scene plan."""

    def __init__(self) -> None:
        self.default_scene = {
            "scene_type": "environment",
            "style": "modern",
            "objects": [],
            "materials": [],
            "lighting": [],
            "camera": {"shot": "medium shot"},
        }

    def plan(self, request: str, memory: Any | None = None) -> dict[str, Any]:
        text = (request or "").strip().lower()
        plan = dict(self.default_scene)

        previous = getattr(memory, "last_project", lambda: None)() if memory is not None else None
        if previous and any(phrase in text for phrase in ("continue previous", "like last time", "previous project")):
            previous_plan = previous.get("plan", {})
            plan = {**self.default_scene, **previous_plan}
            plan["objects"] = list(previous_plan.get("objects", []))
            plan["materials"] = list(previous_plan.get("materials", []))
            plan["lighting"] = list(previous_plan.get("lighting", []))
            plan["camera"] = dict(previous_plan.get("camera", self.default_scene["camera"]))
            return plan

        if "cyberpunk" in text or "sci-fi" in text or "futuristic" in text:
            plan["style"] = "cyberpunk"
            plan["objects"] = ["desk", "computer", "chair", "windows"]
            plan["materials"] = ["metal", "glass", "neon"]
            plan["lighting"] = ["blue neon", "red accent lights"]
            plan["camera"] = {"shot": "wide cinematic"}
            if "spaceship" in text or "bridge" in text:
                plan["scene_type"] = "spaceship bridge"
                plan["objects"] = ["captain console", "navigation screens", "pilot chairs", "observation windows"]
                plan["materials"] = ["brushed metal", "glass", "holographic panels"]
                plan["lighting"] = ["cool console glow", "darker ambient light"]
                plan["camera"] = {"shot": "hero bridge wide shot"}
        elif "command center" in text or "control room" in text:
            plan["scene_type"] = "environment"
            plan["style"] = "sci-fi"
            plan["objects"] = ["console", "screens", "chairs", "walls"]
            plan["materials"] = ["metal", "glass", "holographic"]
            plan["lighting"] = ["cool white rim light", "ambient glow"]
            plan["camera"] = {"shot": "hero shot"}
        elif "room" in text or "apartment" in text or "interior" in text:
            plan["scene_type"] = "interior"
            plan["objects"] = ["sofa", "table", "lamp", "window"]
            plan["materials"] = ["wood", "fabric", "stone"]
            plan["lighting"] = ["soft daylight", "warm fill light"]
            plan["camera"] = {"shot": "wide angle"}
        else:
            plan["objects"] = ["base platform", "primary object"]
            plan["materials"] = ["neutral matte"]
            plan["lighting"] = ["soft key light"]

        if memory is not None:
            previous_styles = getattr(memory, "styles", [])
            if previous_styles:
                plan["style"] = previous_styles[-1]

        return plan

    def summarize(self, plan: dict[str, Any]) -> str:
        return (
            f"Planning {plan['scene_type']} with a {plan['style']} style. "
            f"Objects: {', '.join(plan['objects']) or 'none'}. "
            f"Materials: {', '.join(plan['materials']) or 'none'}."
        )
