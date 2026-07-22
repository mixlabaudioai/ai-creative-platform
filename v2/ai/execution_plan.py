from __future__ import annotations

from typing import Any

from blender.scene_builder import SceneBuilder


class ExecutionPlanner:
    """Convert a scene plan into an ordered set of Blender-oriented actions."""

    def __init__(self) -> None:
        self.scene_builder = SceneBuilder()

    def build(self, plan: dict[str, Any], style: str | None = None, assets: list[str] | None = None) -> list[dict[str, Any]]:
        actions: list[dict[str, Any]] = []
        objects = plan.get("objects") or []
        materials = plan.get("materials") or []
        lighting = plan.get("lighting") or []
        camera = plan.get("camera") or {}

        for asset_name in assets or []:
            actions.append(
                {
                    "action": "create_asset",
                    "tool_name": "create_asset",
                    "object_type": asset_name,
                    "location": [0, 0, 0],
                    "description": f"Create asset {asset_name}",
                }
            )

        for object_name in objects:
            actions.append(
                {
                    "action": "create_asset",
                    "tool_name": "create_asset",
                    "object_type": object_name,
                    "location": [0, 0, 0],
                    "description": f"Place {object_name} in the scene",
                }
            )

        for material_name in materials:
            actions.append(
                {
                    "action": "apply_material",
                    "tool_name": "create_material",
                    "name": f"{material_name} material",
                    "color": self._material_color(style, material_name),
                    "roughness": 0.3,
                    "metallic": material_name in {"metal", "glass", "steel"},
                    "description": f"Apply {material_name} material",
                }
            )

        for light_name in lighting:
            actions.append(
                {
                    "action": "setup_light",
                    "tool_name": "setup_lighting",
                    "type": "AREA",
                    "color": self._light_color(style, light_name),
                    "intensity": 3.0,
                    "description": f"Set up {light_name} lighting",
                }
            )

        if camera:
            actions.append(
                {
                    "action": "setup_camera",
                    "tool_name": "setup_camera",
                    "position": [0, -6, 4],
                    "rotation": [1.0, 0.0, 0.0],
                    "lens": 35,
                    "description": f"Frame the scene with a {camera.get('shot', 'cinematic')} camera shot",
                }
            )

        return actions or [
            {
                "action": "create_asset",
                "tool_name": "create_asset",
                "object_type": "default_object",
                "location": [0, 0, 0],
                "description": "Create a default placeholder object",
            }
        ]

    def build_blender_commands(self, plan: dict[str, Any], style: str | None = None, assets: list[str] | None = None) -> list[dict[str, Any]]:
        actions = self.build(plan, style=style, assets=assets)
        return self.scene_builder.build_from_execution_plan(actions)

    def _material_color(self, style: str | None, material_name: str) -> str:
        palette = {
            "cyberpunk": {"metal": "#00aaff", "glass": "#4f46e5", "neon": "#ff0055"},
            "sci-fi": {"metal": "#64748b", "glass": "#7dd3fc", "holographic": "#a78bfa"},
            "medieval": {"wood": "#8b5a2b", "stone": "#4b5563", "fabric": "#f5f5dc"},
        }
        return palette.get(style or "", {}).get(material_name, "#ffffff")

    def _light_color(self, style: str | None, light_name: str) -> str:
        palette = {
            "cyberpunk": {"blue neon": "#00aaff", "red accent lights": "#ff0055"},
            "sci-fi": {"cool white rim light": "#f8fafc", "ambient glow": "#7dd3fc"},
            "medieval": {"warm candlelight": "#f59e0b", "soft torch glow": "#fbbf24"},
        }
        if style and light_name in palette.get(style, {}):
            return palette[style][light_name]
        return "#ffffff"
