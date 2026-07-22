"""Desktop application composition root."""

from v1.ai.chat import ChatService
from v1.ai.config import get_settings
from v1.dashboard.ui import ChatWindow


class DesktopApp:
    """Compose application services and the desktop UI."""

    def __init__(self) -> None:
        settings = get_settings()
        self.window = ChatWindow(ChatService(settings=settings), settings)

    def run(self) -> None:
        """Run the CustomTkinter event loop."""
        self.window.mainloop()
