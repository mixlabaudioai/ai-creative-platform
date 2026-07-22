import tempfile
import unittest
from pathlib import Path

from calendar.store import CalendarStore
from finance.store import FinanceStore
from social.store import SocialStore
from desktop.window import JarvisWindow


class HubStoreTests(unittest.TestCase):
    def test_finance(self):
        with tempfile.TemporaryDirectory() as directory:
            store = FinanceStore(str(Path(directory) / "finance.json"))
            self.assertTrue(store.add_watchlist("Tesla"))
            self.assertIn("TESLA", store.summary()["watchlist"])

    def test_social(self):
        with tempfile.TemporaryDirectory() as directory:
            store = SocialStore(str(Path(directory) / "social.json"))
            store.add_post("Instagram", "Bridge reveal")
            self.assertEqual(store.summary()["posts"][0]["platform"], "Instagram")

    def test_calendar(self):
        with tempfile.TemporaryDirectory() as directory:
            store = CalendarStore(str(Path(directory) / "calendar.json"))
            store.add_event("Blender work", "tomorrow", "creative")
            self.assertEqual(len(store.events()), 1)
            self.assertEqual(store.remove_event("Blender work"), 1)

    def test_workspace_navigation(self):
        window = JarvisWindow.__new__(JarvisWindow)
        self.assertEqual(window._workspace_from_command("Open Finance"), "finance")
        self.assertEqual(window._workspace_from_command("Show my week"), "calendar")
        self.assertEqual(window._workspace_from_command("Open Meta"), "meta")

    def test_orb_state(self):
        class Status:
            listening = False
            speaking = False

        class Voice:
            status = Status()

        class App:
            voice = Voice()
            status = "ready"

        window = JarvisWindow.__new__(JarvisWindow)
        window.app = App()
        self.assertEqual(window._orb_visual_state()[0], "IDLE")
        App.status = "thinking"
        self.assertEqual(window._orb_visual_state()[0], "THINKING")


if __name__ == "__main__":
    unittest.main()
