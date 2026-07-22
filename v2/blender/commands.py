from __future__ import annotations

from typing import Any

VALID_ACTIONS = {
    "create_scene", "create_cube", "scene_info", "add_lighting", "move_camera",
    "cleanup_scene", "save_project", "render_preview",
}


def validate_command(action: str, kwargs: dict[str, Any] | None = None) -> dict[str, Any]:
    """Validate a Blender action before it is sent to the service layer."""
    if not action or not isinstance(action, str):
        raise ValueError("A valid Blender action is required.")

    normalized = action.strip().lower()
    if normalized not in VALID_ACTIONS:
        raise ValueError(f"Unsupported Blender action: {action}")

    payload: dict[str, Any] = {"action": normalized}
    extra = kwargs or {}

    if normalized == "create_scene":
        prompt = (extra.get("prompt") or "").strip()
        if not prompt:
            raise ValueError("A scene prompt is required for create_scene.")
        payload["prompt"] = prompt
        return payload

    if normalized == "save_project":
        path = (extra.get("path") or "").strip()
        if not path:
            raise ValueError("A project path is required for save_project.")
        payload["path"] = path
        return payload

    if normalized == "render_preview":
        path = (extra.get("path") or "").strip()
        if path:
            payload["path"] = path
        return payload

    if normalized in {"create_cube", "scene_info", "add_lighting", "move_camera", "cleanup_scene"}:
        if extra:
            unexpected = ", ".join(sorted(extra.keys()))
            raise ValueError(f"Unexpected parameters for {normalized}: {unexpected}")
        return payload

    raise ValueError("Command could not be validated.")


def build_command(action: str, kwargs: dict[str, Any] | None = None) -> dict[str, Any]:
    return validate_command(action, kwargs)


def success_message(action: str) -> str:
    messages = {
        "create_scene": "Scene generation requested successfully.",
        "create_cube": "Cube created successfully.",
        "scene_info": "Scene information retrieved successfully.",
        "add_lighting": "Lighting added successfully.",
        "move_camera": "Camera movement requested successfully.",
    }
    return messages.get(action, "Blender command completed.")
