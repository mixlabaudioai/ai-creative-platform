import unittest

from blender.handlers import handle_command
from blender.bridge import BlenderSocketBridge


class LiveCommandPayloadTests(unittest.TestCase):
    def test_live_command_payload(self):
        command = {
            "action": "create_object",
            "parameters": {"name": "desk", "type": "cube"},
        }
        result = handle_command(command)
        self.assertEqual(result["status"], "success")
        self.assertIn("Created cube", result["result"])

        bridge = BlenderSocketBridge()
        self.assertIsNotNone(bridge)


if __name__ == "__main__":
    unittest.main()
