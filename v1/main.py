"""Desktop application entry point."""

from __future__ import annotations

import sys

from v1.ai.logger import get_logger

logger = get_logger(__name__)


def main() -> int:
    """Start the desktop application."""
    logger.info("AI Blender Assistant starting")
    try:
        from v1.dashboard.app import DesktopApp

        application = DesktopApp()
        application.run()
    except ModuleNotFoundError as error:
        logger.error("A required package is missing: %s", error.name)
        print("A required package is missing. Run: pip install -r v1/requirements.txt")
        return 1
    except Exception:
        logger.exception("Application stopped unexpectedly")
        return 1
    logger.info("AI Blender Assistant shut down")
    return 0


if __name__ == "__main__":
    sys.exit(main())
