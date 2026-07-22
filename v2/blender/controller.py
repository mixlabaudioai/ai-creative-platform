from blender.service import BlenderService


class BlenderController:
    """Public controller for Blender operations consumed by the agent and tests."""

    def __init__(self):
        self.service = BlenderService()

    def execute(self, action: str, **kwargs) -> dict:
        action_name = (action or "").strip().lower()
        if action_name == "create_scene":
            return self.service.create_scene(kwargs.get("prompt", ""))
        if action_name == "create_cube":
            return self.service.create_cube()
        if action_name == "scene_info":
            return self.service.get_scene_info()
        if action_name == "add_lighting":
            return self.service.add_lighting()
        if action_name == "move_camera":
            return self.service.move_camera()
        if action_name == "cleanup_scene":
            return self.service.cleanup_scene()
        if action_name == "save_project":
            return self.service.save_project(kwargs.get("path", ""))
        if action_name == "render_preview":
            return self.service.render_preview(kwargs.get("path", ""))

        return {"status": "error", "data": {"message": "Unknown Blender action."}}
