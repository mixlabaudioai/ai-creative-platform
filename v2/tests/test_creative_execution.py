import unittest

from ai.execution_plan import ExecutionPlanner


class ExecutionPlanTests(unittest.TestCase):
    def test_execution_plan_builds_actions(self):
        planner = ExecutionPlanner()
        plan = {
            "objects": ["desk", "chair"],
            "materials": ["metal", "glass"],
            "lighting": ["blue neon"],
            "camera": {"shot": "wide cinematic"},
        }
        actions = planner.build(plan, style="cyberpunk", assets=["computer"])
        self.assertGreaterEqual(len(actions), 4)
        self.assertTrue(any(action["action"] == "setup_camera" for action in actions))


if __name__ == "__main__":
    unittest.main()
