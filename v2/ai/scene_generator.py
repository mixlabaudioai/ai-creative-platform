from __future__ import annotations

from typing import Any

from ai.planner import ScenePlanner
from ai.styles import StyleLibrary
from assets.factory import AssetFactory


class SceneGenerator:
    """Create a structured scene workflow from a high-level prompt."""

    def __init__(self, planner: ScenePlanner | None = None, style_library: StyleLibrary | None = None):
        self.planner = planner or ScenePlanner()
        self.style_library = style_library or StyleLibrary()
        self.asset_factory = AssetFactory()

    def _load_asset(self, asset_name: str) -> dict[str, Any] | None:
        try:
            return self.asset_factory.load_asset(asset_name)
        except (FileNotFoundError, ValueError, OSError):
            return None

    def generate(self, prompt: str) -> dict[str, Any]:
        plan = self.planner.plan(prompt)
        style_name = self.style_library.detect_style(prompt)
        style = self.style_library.get_style(style_name) or {}

        scene_type = plan.get("scene_type") or "room"
        asset_name = self._infer_asset(scene_type, style_name)
        asset = self._load_asset(asset_name) if asset_name else None

        steps = [
            {
                "action": "create_scene",
                "description": f"Create a {scene_type} scene matching the prompt.",
            },
            {
                "action": "apply_style",
                "description": f"Apply the {style_name} style with materials and lighting presets.",
            },
            {
                "action": "place_assets",
                "description": f"Populate the scene with reusable assets from {asset_name or 'default'}.",
            },
            {
                "action": "set_camera",
                "description": f"Frame the composition with a {style.get('camera_style', 'cinematic')} camera setup.",
            },
        ]

        return {
            "prompt": prompt,
            "mode": "generation",
            "scene_type": scene_type,
            "style": style_name,
            "plan": plan,
            "asset": asset,
            "style_profile": style,
            "steps": steps,
        }

    def iterate_scene(self, prompt: str) -> dict[str, Any]:
        style_name = self.style_library.detect_style(prompt)
        style = self.style_library.get_style(style_name) or {}
        steps = [
            {"action": "review_scene", "description": "Review the current composition and materials."},
            {"action": "refine_lighting", "description": "Adjust lighting to match the new prompt."},
            {"action": "adjust_materials", "description": f"Apply {', '.join(style.get('materials', []))} palette tweaks."},
            {"action": "reframe_camera", "description": f"Update the shot to a {style.get('camera_style', 'cinematic')} framing."},
        ]
        return {
            "prompt": prompt,
            "mode": "iteration",
            "style": style_name,
            "style_profile": style,
            "steps": steps,
        }

    def _infer_asset(self, scene_type: str, style_name: str) -> str | None:
        if style_name == "cyberpunk" and scene_type in {"room", "interior"}:
            return "cyberpunk_room"
        if style_name == "sci-fi" and scene_type in {"room", "interior", "command center"}:
            return "sci_fi_command_center"
        if "spaceship" in scene_type:
            return "spaceship"
        return None
