import unittest

from ai.execution_plan import ExecutionPlanner
from blender.scene_builder import SceneBuilder
from assets.factory import AssetFactory


class SceneAuthoringTests(unittest.TestCase):
    def test_scene_builder(self):
        builder = SceneBuilder()
        command = builder.create_object({"name": "desk", "dimensions": [2, 1, 1]})
        self.assertEqual(command["action"], "create_object")
        self.assertEqual(command["parameters"]["name"], "desk")

    def test_asset_factory(self):
        factory = AssetFactory()
        asset = factory.create_asset("cyberpunk_desk", "mesh", "metal", [2, 1, 1])
        self.assertEqual(asset["name"], "cyberpunk_desk")
        self.assertEqual(asset["material"], "metal")

    def test_material_generation(self):
        builder = SceneBuilder()
        command = builder.create_material({"name": "metal", "color": "#00aaff"})
        self.assertEqual(command["action"], "create_material")
        self.assertEqual(command["parameters"]["name"], "metal")
        self.assertEqual(command["parameters"]["color"], "#00aaff")

    def test_execution_to_blender(self):
        planner = ExecutionPlanner()
        plan = {
            "objects": ["desk"],
            "materials": ["metal"],
            "lighting": ["blue neon"],
            "camera": {"shot": "wide cinematic"},
        }
        actions = planner.build(plan, style="cyberpunk")
        builder = SceneBuilder()
        commands = builder.build_from_execution_plan(actions)
        self.assertTrue(any(command["action"] == "create_object" for command in commands))
        self.assertTrue(any(command["action"] == "apply_material" for command in commands))
        self.assertTrue(any(command["action"] == "create_light" for command in commands))
        self.assertTrue(any(command["action"] == "create_camera" for command in commands))


if __name__ == "__main__":
    unittest.main()
