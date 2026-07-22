"""Small non-blocking animation primitives for Tk's event loop."""

from __future__ import annotations

from collections.abc import Callable
import math


class AnimationClock:
    """Call registered animation callbacks at a smooth, bounded interval."""

    def __init__(self, root: object, interval_ms: int = 33) -> None:
        self._root = root
        self._interval_ms = interval_ms
        self._phase = 0.0
        self._callbacks: list[Callable[[float], None]] = []
        self._running = False

    def add(self, callback: Callable[[float], None]) -> None:
        self._callbacks.append(callback)

    def start(self) -> None:
        if not self._running:
            self._running = True
            self._tick()

    def stop(self) -> None:
        self._running = False

    def _tick(self) -> None:
        if not self._running:
            return
        self._phase += 0.055
        for callback in self._callbacks:
            callback(self._phase)
        self._root.after(self._interval_ms, self._tick)


def pulse(phase: float) -> float:
    """Return a normalized, soft pulse value."""
    return (math.sin(phase) + 1.0) / 2.0
