"""Supported Jarvis operating modes."""

from __future__ import annotations

QUICK = "QUICK"
CREATOR = "CREATOR"
DIRECTOR = "DIRECTOR"
MODES = (QUICK, CREATOR, DIRECTOR)
DEFAULT_MODE = CREATOR


def normalize_mode(mode: str | None) -> str:
    value = (mode or DEFAULT_MODE).strip().upper()
    return value if value in MODES else DEFAULT_MODE


def mode_description(mode: str | None) -> str:
    descriptions = {
        QUICK: "Fast responses and simple commands.",
        CREATOR: "Scene planning and creative workflows.",
        DIRECTOR: "Detailed plans with deeper validation.",
    }
    return descriptions[normalize_mode(mode)]
