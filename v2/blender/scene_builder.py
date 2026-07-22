from __future__ import annotations

from typing import Any


class SceneBuilder:
    """Translate execution-plan actions into concrete Blender command payloads."""

    def create_object(self, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
        params = parameters or {}
        return {
            "action": "create_object",
            "parameters": {
                "name": params.get("name", "object"),
                "type": params.get("type", "mesh"),
                "dimensions": params.get("dimensions", [2, 2, 2]),
                "location": params.get("location", [0, 0, 0]),
                "rotation": params.get("rotation", [0, 0, 0]),
            },
        }

    def create_material(self, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
        params = parameters or {}
        return {
            "action": "create_material",
            "parameters": {
                "name": params.get("name", "material"),
                "color": params.get("color", "#ffffff"),
                "roughness": params.get("roughness", 0.5),
                "metallic": params.get("metallic", False),
            },
        }

    def apply_material(self, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
        params = parameters or {}
        return {
            "action": "apply_material",
            "parameters": {
                "name": params.get("name", "material"),
                "target": params.get("target", "object"),
            },
        }

    def create_light(self, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
        params = parameters or {}
        return {
            "action": "create_light",
            "parameters": {
                "name": params.get("name", "light"),
                "type": params.get("type", "AREA"),
                "color": params.get("color", "#ffffff"),
                "intensity": params.get("intensity", 3.0),
            },
        }

    def create_camera(self, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
        params = parameters or {}
        return {
            "action": "create_camera",
            "parameters": {
                "name": params.get("name", "camera"),
                "position": params.get("position", [0, -6, 4]),
                "rotation": params.get("rotation", [1.0, 0.0, 0.0]),
                "lens": params.get("lens", 35),
            },
        }

    def build_from_execution_plan(self, actions: list[dict[str, Any]]) -> list[dict[str, Any]]:
        commands: list[dict[str, Any]] = []
        for action in actions:
            action_name = action.get("action")
            tool_name = action.get("tool_name")
            if action_name == "create_asset":
                commands.append(self.create_object({"name": action.get("object_type", "object"), **action}))
            elif action_name == "apply_material":
                commands.append(self.apply_material({"name": action.get("name", "material"), **action}))
            elif action_name == "setup_light":
                commands.append(self.create_light({"name": action.get("description", "light"), **action}))
            elif action_name == "setup_camera":
                commands.append(self.create_camera({"name": action.get("description", "camera"), **action}))
            elif tool_name == "create_material":
                commands.append(self.create_material(action))
            else:
                commands.append({"action": action_name or "unknown", "parameters": action})
        return commands
