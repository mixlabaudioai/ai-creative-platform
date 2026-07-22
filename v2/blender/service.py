from blender.commands import build_command, success_message
from blender.connector import BlenderConnector


class BlenderService:
    """Translate validated Blender actions into socket commands."""

    def __init__(self):
        self.client = BlenderConnector()

    def _dispatch(self, action: str, **kwargs) -> dict:
        try:
            command = build_command(action, kwargs)
            response = self.client.send(command)
            if response.get("status") == "ok":
                return {
                    "status": "ok",
                    "data": {
                        "message": success_message(action),
                        "action": action,
                        "response": response.get("data", {}),
                    },
                }
            return {
                "status": "error",
                "data": {"message": response.get("data", {}).get("message", "Blender command failed"), "action": action},
            }
        except ValueError as exc:
            return {"status": "error", "data": {"message": str(exc), "action": action}}

    def create_scene(self, prompt: str) -> dict:
        return self._dispatch("create_scene", prompt=prompt)

    def create_cube(self) -> dict:
        return self._dispatch("create_cube")

    def get_scene_info(self) -> dict:
        return self._dispatch("scene_info")

    def add_lighting(self) -> dict:
        return self._dispatch("add_lighting")

    def move_camera(self) -> dict:
        return self._dispatch("move_camera")

    def cleanup_scene(self) -> dict:
        return self._dispatch("cleanup_scene")

    def save_project(self, path: str) -> dict:
        return self._dispatch("save_project", path=path)

    def render_preview(self, path: str = "") -> dict:
        return self._dispatch("render_preview", path=path) if path else self._dispatch("render_preview")
