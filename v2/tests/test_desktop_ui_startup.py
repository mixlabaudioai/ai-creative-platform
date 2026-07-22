import unittest

from desktop.app import JarvisDesktopApp
from desktop.window import JarvisWindow


class DesktopUIStartupTests(unittest.TestCase):
    def test_desktop_ui_startup(self):
        app = JarvisDesktopApp(root=".")
        window = JarvisWindow(app=app)
        self.assertEqual(window.app.mode, "CREATOR")
        self.assertIsNotNone(window.root)
        window.close()


if __name__ == "__main__":
    unittest.main()
