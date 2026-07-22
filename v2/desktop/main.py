from __future__ import annotations

import sys
from pathlib import Path

from desktop.app import JarvisDesktopApp
from desktop.window import JarvisWindow


def main() -> int:
    app = JarvisDesktopApp(root=str(Path(__file__).resolve().parent.parent))
    window = JarvisWindow(app=app)
    window.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
