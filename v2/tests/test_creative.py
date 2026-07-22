import unittest
import tempfile
from unittest.mock import patch

from ai.agent import Agent
from ai.memory import Memory
from ai.planner import ScenePlanner
from tools.registry import ToolRegistry


class CreativeDirectorTests(unittest.TestCase):
    def test_scene_planner(self):
        planner = ScenePlanner()
        plan = planner.plan("Create a futuristic cyberpunk apartment")
        self.assertEqual(plan["style"], "cyberpunk")
        self.assertIn("desk", plan["objects"])
        self.assertIn("neon", plan["materials"])

    def test_creative_tools(self):
        registry = ToolRegistry()
        result = registry.execute("create_material", {"name": "Neon", "color": "#00ffff", "roughness": 0.2, "metallic": True})
        self.assertEqual(result["type"], "tool")
        self.assertIn("Neon", result["content"])

    def test_scene_memory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            memory = Memory(file_path=f"{temp_dir}/creative-memory.json")
            memory.record_scene({"scene_type": "interior", "style": "cyberpunk", "objects": ["desk"], "materials": ["metal"], "lighting": ["neon"], "camera": {"shot": "wide"}})
            self.assertEqual(memory.styles[-1], "cyberpunk")
            self.assertEqual(len(memory.scenes), 1)

    def test_complex_request(self):
        agent = Agent()
        with patch.object(agent.tools, "execute", side_effect=[
            {"type": "tool", "content": "Environment setup"},
            {"type": "tool", "content": "Material created"},
            {"type": "tool", "content": "Lighting configured"},
            {"type": "tool", "content": "Camera configured"},
        ]):
            result = agent.process("Make a sci-fi command center")
            self.assertIn("Planning", result)
            self.assertIn("Creating scene now", result)


if __name__ == "__main__":
    unittest.main()
