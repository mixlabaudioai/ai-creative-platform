import unittest

from desktop.app import JarvisDesktopApp


class DesktopStartupTests(unittest.TestCase):
    def test_desktop_startup(self):
        app = JarvisDesktopApp(root=".")
        app.start()
        status = app.get_status()
        self.assertEqual(status["status"], "ready")
        self.assertIn(status["mode"], {"QUICK", "CREATOR", "DIRECTOR"})
        self.assertTrue(status["memory_loaded"])
        app.stop()


if __name__ == "__main__":
    unittest.main()
