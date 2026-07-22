"""Visual tokens for the Jarvis Creative Command Center."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Theme:
    """Central source of truth for the command-center visual language."""

    space: str = "#070B14"
    space_highlight: str = "#0D1830"
    glass: str = "#101B31"
    glass_hover: str = "#152849"
    glass_subtle: str = "#0B1426"
    text: str = "#F2F7FF"
    muted: str = "#91A4C3"
    blue: str = "#53C9FF"
    blue_dim: str = "#1D6A9B"
    green: str = "#58E6A8"
    amber: str = "#F9BE62"
    red: str = "#FF657A"
    violet: str = "#AA8CFF"
    radius: int = 22
    input_radius: int = 28
    panel_padding: int = 16
    animation_ms: int = 33
    pulse_ms: int = 680
    font: str = "SF Pro Display"
    mono_font: str = "SF Mono"


THEME = Theme()
