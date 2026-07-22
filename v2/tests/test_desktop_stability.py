import json
import tempfile
import unittest
from pathlib import Path

from ai.memory import Memory
from desktop.app import JarvisDesktopApp


class DesktopStabilityTests(unittest.TestCase):
    def test_memory_load_failure_is_reported(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            memory_path = Path(temp_dir) / "memory.json"
            memory_path.write_text("{not valid json", encoding="utf-8")

            memory = Memory(file_path=str(memory_path))

            self.assertTrue(memory.load_error)
            self.assertEqual(memory.messages, [])

    def test_desktop_startup_reports_provider_warning(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            app = JarvisDesktopApp(root=temp_dir)
            app.settings["provider"] = "gemini"
            app.start()

            status = app.get_status()
            self.assertTrue(status["warnings"])
            self.assertIn("provider", " ".join(status["warnings"]).lower())


if __name__ == "__main__":
    unittest.main()
