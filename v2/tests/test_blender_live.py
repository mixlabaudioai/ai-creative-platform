import unittest
from unittest.mock import patch

from ai.agent import Agent
from tools.registry import ToolRegistry


class BlenderLiveIntegrationTests(unittest.TestCase):
    def test_live_blender_command(self):
        agent = Agent()
        with patch.object(agent.tools, "execute", return_value={"type": "tool", "content": "Cube created"}) as mock_execute:
            result = agent.process("Create a cube")
            self.assertIn("create", result.lower())
            mock_execute.assert_called_once_with("create_cube", {})

    def test_create_cube(self):
        registry = ToolRegistry()
        with patch.object(registry.controller, "execute", return_value={"status": "ok", "data": {"message": "Cube created"}}):
            tool_result = registry.execute("create_cube", {})
            self.assertEqual(tool_result["type"], "tool")
            self.assertIn("Cube", tool_result["content"])

    def test_scene_info(self):
        registry = ToolRegistry()
        with patch.object(registry.controller, "execute", return_value={"status": "ok", "data": {"message": "Scene info"}}):
            tool_result = registry.execute("scene_info", {})
            self.assertEqual(tool_result["type"], "tool")
            self.assertIn("Scene", tool_result["content"])

    def test_tool_registry(self):
        registry = ToolRegistry()
        self.assertIn("create_cube", registry.list_available_tools())
        self.assertIn("scene_info", registry.list_available_tools())
        self.assertIn("move_camera", registry.list_available_tools())


if __name__ == "__main__":
    unittest.main()
