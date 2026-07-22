import unittest

from voice.assistant import VoiceAssistant


class VoiceAssistantTests(unittest.TestCase):
    def test_wake_phrase_routing(self):
        voice = VoiceAssistant()
        self.assertTrue(voice.contains_wake_phrase("Jarvis create a spaceship"))
        self.assertEqual(voice.strip_wake_phrase("Jarvis create a spaceship"), "create a spaceship")

    def test_optional_voice_does_not_block_text(self):
        voice = VoiceAssistant()
        self.assertIsInstance(voice.status.enabled, bool)
        self.assertFalse(voice.contains_wake_phrase("computer create a spaceship"))


if __name__ == "__main__":
    unittest.main()
