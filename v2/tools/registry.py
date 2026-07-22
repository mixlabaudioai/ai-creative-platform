from __future__ import annotations

from typing import Any

from blender.controller import BlenderController
from tools.creative_tools import (
    create_asset,
    create_environment,
    create_material,
    setup_camera,
    setup_lighting,
)


class ToolRegistry:
    """Register the tool actions Jarvis can expose to the agent layer."""

    def __init__(self):
        self.controller = BlenderController()
        self._tools = {
            "create_cube": self.create_cube,
            "create_scene": self.create_scene,
            "scene_info": self.scene_info,
            "add_lighting": self.add_lighting,
            "move_camera": self.move_camera,
            "cleanup_scene": self.cleanup_scene,
            "save_project": self.save_project,
            "render_preview": self.render_preview,
            "create_environment": self.create_environment_tool,
            "create_material": self.create_material_tool,
            "setup_lighting": self.setup_lighting_tool,
            "setup_camera": self.setup_camera_tool,
            "create_asset": self.create_asset_tool,
        }

    def list_available_tools(self) -> list[str]:
        return sorted(self._tools.keys())

    def describe_tools(self) -> str:
        return "\n".join(
            [
                "- create_cube: create a basic cube in Blender",
                "- create_scene: create or initialize a Blender scene",
                "- scene_info: report the current scene state",
                "- add_lighting: add lighting to the active scene",
                "- move_camera: move the active camera",
                "- cleanup_scene: remove current scene objects",
                "- save_project: save the current Blender project",
                "- render_preview: render a preview image",
                "- create_environment: build a scene environment",
                "- create_material: assign a material to the scene",
                "- setup_lighting: configure scene lighting",
                "- setup_camera: configure the camera shot",
                "- create_asset: add an object asset",
            ]
        )

    def execute(self, tool_name: str, kwargs: dict[str, Any]) -> dict[str, Any]:
        if tool_name not in self._tools:
            return {"type": "error", "content": f"Unknown tool: {tool_name}"}
        return self._tools[tool_name](kwargs)

    def create_cube(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = self.controller.execute("create_cube")
        return {"type": "tool", "content": result["data"]["message"]}

    def create_scene(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        result = self.controller.execute("create_scene", prompt=prompt)
        return {"type": "tool", "content": result["data"]["message"]}

    def scene_info(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = self.controller.execute("scene_info")
        return {"type": "tool", "content": result["data"]["message"]}

    def add_lighting(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = self.controller.execute("add_lighting")
        return {"type": "tool", "content": result["data"]["message"]}

    def move_camera(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = self.controller.execute("move_camera")
        return {"type": "tool", "content": result["data"]["message"]}

    def cleanup_scene(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = self.controller.execute("cleanup_scene")
        return {"type": "tool", "content": result["data"]["message"]}

    def save_project(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = self.controller.execute("save_project", path=kwargs.get("path", ""))
        return {"type": "tool", "content": result["data"]["message"]}

    def render_preview(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = self.controller.execute("render_preview", path=kwargs.get("path", ""))
        return {"type": "tool", "content": result["data"]["message"]}

    def create_environment_tool(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = create_environment(kwargs)
        return {"type": "tool", "content": result["data"]["message"]}

    def create_material_tool(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = create_material(kwargs)
        return {"type": "tool", "content": result["data"]["message"]}

    def setup_lighting_tool(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = setup_lighting(kwargs)
        return {"type": "tool", "content": result["data"]["message"]}

    def setup_camera_tool(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = setup_camera(kwargs)
        return {"type": "tool", "content": result["data"]["message"]}

    def create_asset_tool(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        result = create_asset(kwargs)
        return {"type": "tool", "content": result["data"]["message"]}
