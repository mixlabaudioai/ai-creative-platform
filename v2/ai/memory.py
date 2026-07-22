import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class Memory:
    """Persist conversation history and scene preferences for creative workflows."""

    def __init__(self, file_path: str | None = None):
        base_dir = Path(__file__).resolve().parent.parent
        self.file = file_path or str(base_dir / "conversations" / "memory.json")
        self._ensure_storage()
        self.load_error = False
        self.messages: list[dict[str, Any]] = []
        self.scenes: list[dict[str, Any]] = []
        self.styles: list[str] = []
        self.favorite_styles: list[str] = []
        self.projects: list[dict[str, Any]] = []
        self.blender_projects: list[dict[str, Any]] = []
        self.recent_commands: list[dict[str, Any]] = []
        self.preferences: dict[str, Any] = {}
        self.messages: list[dict[str, Any]] = self.load()
        self._hydrate_context()

    def _ensure_storage(self) -> None:
        directory = os.path.dirname(self.file)
        if directory:
            os.makedirs(directory, exist_ok=True)

    def load(self) -> list[dict[str, Any]]:
        self.load_error = False
        if os.path.exists(self.file):
            try:
                with open(self.file, "r", encoding="utf-8") as handle:
                    data = json.load(handle)
            except (json.JSONDecodeError, OSError, TypeError):
                self.load_error = True
                return []

            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                self.scenes = data.get("scenes", [])
                self.styles = data.get("styles", [])
                self.favorite_styles = data.get("favorite_styles", [])
                self.projects = data.get("projects", [])
                self.blender_projects = data.get("blender_projects", [])
                self.recent_commands = data.get("recent_commands", [])
                self.preferences = data.get("preferences", {})
                return data.get("messages", [])
        return []

    def save(self) -> None:
        try:
            with open(self.file, "w", encoding="utf-8") as handle:
                json.dump(
                    {
                        "messages": self.messages,
                        "scenes": self.scenes,
                        "styles": self.styles,
                        "favorite_styles": self.favorite_styles,
                        "projects": self.projects,
                        "blender_projects": self.blender_projects,
                        "recent_commands": self.recent_commands,
                        "preferences": self.preferences,
                    },
                    handle,
                    indent=4,
                )
            self.load_error = False
        except OSError:
            self.load_error = True

    def _hydrate_context(self) -> None:
        for message in self.messages:
            if message.get("role") == "assistant" and message.get("content"):
                lower_text = message["content"].lower()
                if "cyberpunk" in lower_text:
                    self.styles.append("cyberpunk")
                if "sci-fi" in lower_text:
                    self.styles.append("sci-fi")
                for style in self.favorite_styles:
                    if style not in self.styles:
                        self.styles.append(style)

    def add_user(self, message: str) -> None:
        self.messages.append({"role": "user", "content": message})
        self.save()

    def add_assistant(self, message: str) -> None:
        self.messages.append({"role": "assistant", "content": message})
        self.save()

    def record_scene(self, plan: dict[str, Any]) -> None:
        self.scenes.append(plan)
        style = plan.get("style")
        if style and style not in self.styles:
            self.styles.append(style)
        if style and style not in self.favorite_styles:
            self.favorite_styles.append(style)
        if "preferences" not in self.preferences:
            self.preferences["preferences"] = {}
        self.preferences["last_scene"] = plan
        self.preferences["last_scene_plan"] = plan
        self.preferences["last_style"] = style
        self.save()

    def update_scene_context(self, generated: dict[str, Any]) -> None:
        asset_names = []
        asset = generated.get("asset") or {}
        if isinstance(asset, dict) and asset.get("name"):
            asset_names.append(asset["name"])
        self.preferences["last_scene_plan"] = generated.get("plan")
        self.preferences["last_style"] = generated.get("style")
        self.preferences["last_assets"] = asset_names
        self.save()

    def remember_style(self, style: str) -> None:
        style = (style or "").strip().lower()
        if style and style not in self.favorite_styles:
            self.favorite_styles.append(style)
        if style and style not in self.styles:
            self.styles.append(style)
        self.preferences["favorite_style"] = style
        self.save()

    def record_project(self, name: str, plan: dict[str, Any], blender_project: str | None = None) -> None:
        project = {
            "name": name or plan.get("scene_type", "project"),
            "plan": plan,
            "blender_project": blender_project,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self.projects.append(project)
        self.projects = self.projects[-25:]
        if blender_project:
            self.blender_projects.append({"name": project["name"], "path": blender_project, "updated_at": project["updated_at"]})
            self.blender_projects = self.blender_projects[-25:]
        self.preferences["last_project"] = project
        self.save()

    def record_command(self, command: str, result: str | None = None) -> None:
        self.recent_commands.append({
            "command": command,
            "result": result,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        self.recent_commands = self.recent_commands[-50:]
        self.save()

    def last_project(self) -> dict[str, Any] | None:
        return self.projects[-1] if self.projects else self.preferences.get("last_project")

    def update_execution(self, execution: list[dict[str, Any]]) -> None:
        self.preferences["last_execution"] = execution
        self.save()

    def update_authoring_state(self, generated_objects: list[str] | None = None, materials_used: list[str] | None = None, camera_setup: dict[str, Any] | None = None, lighting_setup: list[str] | None = None) -> None:
        self.preferences["generated_objects"] = generated_objects or []
        self.preferences["materials_used"] = materials_used or []
        self.preferences["camera_setup"] = camera_setup or {}
        self.preferences["lighting_setup"] = lighting_setup or []
        self.save()

    def get_conversation(self) -> str:
        return "\n".join(
            f"{message['role']}: {message['content']}" for message in self.messages
        )

    def clear(self) -> None:
        self.messages = []
        self.scenes = []
        self.styles = []
        self.favorite_styles = []
        self.projects = []
        self.blender_projects = []
        self.recent_commands = []
        self.preferences = {}
        self.save()
