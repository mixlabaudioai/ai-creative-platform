"""Background work controller; no network or Blender call runs on the UI thread."""

from __future__ import annotations

from queue import Empty, Queue
import threading
from typing import Any

from desktop.app import JarvisDesktopApp


class DesktopController:
    """Serialize service work and expose completed events to the view."""

    def __init__(self, app: JarvisDesktopApp) -> None:
        self.app = app
        self._events: Queue[tuple[str, Any]] = Queue()
        self._busy = False

    @property
    def busy(self) -> bool:
        return self._busy

    def start(self) -> None:
        self._run("started", self.app.start)

    def send(self, message: str) -> None:
        self._run("response", lambda: self.app.send_message(message))

    def reconnect_blender(self) -> None:
        self._run("blender", self.app.reconnect_blender)

    def snapshot(self) -> None:
        self._run("status", self.app.get_status)

    def drain(self) -> list[tuple[str, Any]]:
        events: list[tuple[str, Any]] = []
        while True:
            try:
                events.append(self._events.get_nowait())
            except Empty:
                return events

    def _run(self, event: str, action: Any) -> None:
        def worker() -> None:
            self._busy = True
            try:
                self._events.put((event, action()))
            except Exception:
                self._events.put((event, None))
            finally:
                self._busy = False

        threading.Thread(target=worker, daemon=True).start()
