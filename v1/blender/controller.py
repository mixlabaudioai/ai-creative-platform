"""Facade for future Blender bridge integration."""

from v1.blender.generator import SceneGenerator, SceneRequest


class BlenderController:
    """Generate safe script payloads without requiring Blender to be running."""

    def __init__(self, generator: SceneGenerator | None = None) -> None:
        self._generator = generator or SceneGenerator()

    def create_scene(self, prompt: str) -> str:
        """Return a Blender Python script for the supplied scene description."""
        return self._generator.generate(SceneRequest(prompt=prompt))
