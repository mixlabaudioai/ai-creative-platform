import unittest

from ai.agent import Agent


class AgentSceneRoutingTests(unittest.TestCase):
    def test_agent_scene_routing(self):
        agent = Agent()
        response = agent.process("Create a cyberpunk apartment")
        self.assertIn("Planning", response)
        self.assertTrue("Execution plan created" in response or "Creating scene now" in response)

    def test_scene_continuation(self):
        agent = Agent()
        first = agent.process("Create a cyberpunk apartment")
        second = agent.process("Make it darker")
        self.assertIn("dark", second.lower())

    def test_creative_conversation(self):
        agent = Agent()
        first = agent.process("Create a medieval castle")
        second = agent.process("Add more detail")
        self.assertIn("detail", second.lower())


if __name__ == "__main__":
    unittest.main()
