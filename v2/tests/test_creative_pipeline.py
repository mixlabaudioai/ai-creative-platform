import unittest

from ai.scene_generator import SceneGenerator
from ai.styles import StyleLibrary
from ai.vision import VisionInterface


class CreativePipelineTests(unittest.TestCase):
    def test_style_library_detects_cyberpunk(self):
        styles = StyleLibrary()
        self.assertEqual(styles.detect_style("Create a cyberpunk room with neon lights"), "cyberpunk")

    def test_scene_generator_builds_steps(self):
        generator = SceneGenerator()
        result = generator.generate("Create a cyberpunk room with a neon desk")
        self.assertIn("steps", result)
        self.assertGreaterEqual(len(result["steps"]), 4)
        self.assertEqual(result["style"], "cyberpunk")

    def test_vision_interface_returns_placeholder(self):
        vision = VisionInterface()
        result = vision.analyze_reference(image_path="/tmp/test.png", prompt="A cool room")
        self.assertIn("summary", result)
        self.assertEqual(result["image_path"], "/tmp/test.png")

    def test_scene_generator_supports_iteration(self):
        generator = SceneGenerator()
        result = generator.iterate_scene("Improve this scene with warmer lighting")
        self.assertEqual(result["mode"], "iteration")
        self.assertTrue(any(step["action"] == "refine_lighting" for step in result["steps"]))


if __name__ == "__main__":
    unittest.main()
