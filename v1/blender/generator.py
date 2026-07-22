"""Blender scene generation use case."""

from __future__ import annotations

from dataclasses import dataclass

from v1.blender.scripts import create_scene_script


@dataclass(frozen=True, slots=True)
class SceneRequest:
    """Validated request for one generated Blender scene."""

    prompt: str


class SceneGenerator:
    """Create deterministic Blender script payloads from a user request."""

    def generate(self, request: SceneRequest) -> str:
        prompt = request.prompt.strip()
        if not prompt:
            raise ValueError("A Blender scene description is required.")
        return create_scene_script(prompt)
