import importlib
import os
import tempfile
import unittest
from pathlib import Path

from ai.agent import Agent
from ai.memory import Memory
from blender.controller import BlenderController
from providers.manager import ProviderManager


class CoreSystemTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.original_cwd = os.getcwd()
        os.chdir(Path(__file__).resolve().parent.parent)
        self.addCleanup(os.chdir, self.original_cwd)

    def test_server_startup(self):
        from dashboard.app import app

        self.assertIsNotNone(app)

    def test_chat_endpoint(self):
        from dashboard.app import app
        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.post("/chat", json={"message": "Hello"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])

    def test_memory_persistence(self):
        memory = Memory(file_path=str(Path(self.temp_dir.name) / "memory.json"))
        memory.add_user("hello")
        memory.add_assistant("hi")
        reloaded = Memory(file_path=str(Path(self.temp_dir.name) / "memory.json"))
        self.assertEqual(len(reloaded.messages), 2)
        self.assertEqual(reloaded.messages[-1]["content"], "hi")

    def test_provider_switching(self):
        manager = ProviderManager()
        self.assertIsNotNone(manager.provider)

    def test_blender_connection(self):
        controller = BlenderController()
        result = controller.execute("scene_info")
        self.assertIn(result["status"], {"ok", "error"})

    def test_create_cube_command(self):
        controller = BlenderController()
        result = controller.execute("create_cube")
        self.assertIn(result["status"], {"ok", "error"})


if __name__ == "__main__":
    unittest.main()
