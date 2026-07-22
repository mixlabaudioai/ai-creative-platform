"""CustomTkinter Jarvis Creative Command Center view."""

from __future__ import annotations

import platform
import tkinter as tk
from typing import Any

import customtkinter as ctk

from desktop.animations import AnimationClock
from desktop.app import JarvisDesktopApp
from desktop.controller import DesktopController
from desktop.theme import THEME
from desktop.widgets import (
    AnimatedCard,
    CommandInput,
    ConversationView,
    GlowButton,
    GlassPanel,
    OrbitCanvas,
    StatusDot,
)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class JarvisWindow(ctk.CTk):
    """A lightweight, non-blocking Jarvis workstation."""

    def __init__(self, app: JarvisDesktopApp | None = None) -> None:
        super().__init__()
        # Compatibility alias for integrations that previously accessed
        # ``window.root`` when JarvisWindow wrapped a separate Tk instance.
        self.root = self
        self.app = app or JarvisDesktopApp(root=".")
        self.controller = DesktopController(self.app)
        self._phase = 0.0
        self._last_status: dict[str, Any] = {}
        self._build_window()
        self._build_scene()
        self._clock = AnimationClock(self, THEME.animation_ms)
        self._clock.add(self._animate)
        self._clock.start()
        self.after(45, self._drain_events)
        self.after(2500, self._poll_status)
        self.controller.start()

    def _build_window(self) -> None:
        self.title("Jarvis — Creative Command Center")
        self.geometry(self.app.settings.get("window_geometry", "1220x820"))
        self.minsize(920, 650)
        self.configure(fg_color=THEME.space)
        if self.app.settings.get("borderless", False):
            self.overrideredirect(True)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._apply_native_effects()
        self.bind("<Command-k>", lambda _: self.command_input.focus_set())
        self.bind("<Control-k>", lambda _: self.command_input.focus_set())

    def _apply_native_effects(self) -> None:
        """Request native translucency where Tk supports it, then fall back silently."""
        try:
            self.wm_attributes("-alpha", float(self.app.settings.get("glass_opacity", 0.96)))
        except tk.TclError:
            pass
        try:
            # Only supported by selected Tk/window-manager combinations.
            self.wm_attributes("-transparent", "#070B14")
        except tk.TclError:
            pass
        # Tk does not expose macOS vibrancy or Windows acrylic directly; alpha is
        # the safe native fallback while the glass palette preserves the effect.
        _ = platform.system()

    def _build_scene(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        header = ctk.CTkFrame(self, fg_color="transparent", height=64)
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(18, 6))
        header.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(header, text="JARVIS", font=(THEME.font, 25, "bold"), text_color=THEME.text).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="CREATIVE COMMAND CENTER", font=(THEME.font, 11, "bold"), text_color=THEME.muted).grid(row=1, column=0, sticky="w")
        self.status_dot = StatusDot(header)
        self.status_dot.grid(row=0, column=2, rowspan=2, padx=(0, 7))
        self.status_label = ctk.CTkLabel(header, text="Initializing", text_color=THEME.muted, font=(THEME.font, 12))
        self.status_label.grid(row=0, column=3, rowspan=2, sticky="e")

        workspace = ctk.CTkFrame(self, fg_color="transparent")
        workspace.grid(row=1, column=0, sticky="nsew", padx=24)
        workspace.grid_columnconfigure(0, weight=1)
        workspace.grid_columnconfigure(1, weight=3)
        workspace.grid_rowconfigure(1, weight=1)

        self.orbit = OrbitCanvas(workspace)
        self.orbit.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 4))
        self._build_cards(workspace)
        self.conversation = ConversationView(workspace)
        self.conversation.grid(row=1, column=1, sticky="nsew", padx=(12, 0), pady=(8, 10))
        self.conversation.add("assistant", "Jarvis is restoring your creative workspace.")

        composer = GlassPanel(self)
        composer.grid(row=2, column=0, sticky="ew", padx=120, pady=(4, 26))
        composer.grid_columnconfigure(0, weight=1)
        self.command_input = CommandInput(composer, self._send)
        self.command_input.grid(row=0, column=0, sticky="ew", padx=(12, 8), pady=10)
        GlowButton(composer, text="Send", width=78, height=40, command=lambda: self._send(self.command_input.value())).grid(row=0, column=1, padx=(0, 12), pady=10)
        self.command_input.focus_set()

    def _build_cards(self, parent: object) -> None:
        rail = ctk.CTkFrame(parent, fg_color="transparent")
        rail.grid(row=1, column=0, sticky="nsew", pady=(8, 10))
        rail.grid_columnconfigure(0, weight=1)
        self.system_card = AnimatedCard(rail, "System")
        self.memory_card = AnimatedCard(rail, "Memory")
        self.blender_card = AnimatedCard(rail, "Blender")
        self.voice_card = AnimatedCard(rail, "Voice")
        self.execution_card = AnimatedCard(rail, "Execution")
        for row, card in enumerate((self.system_card, self.memory_card, self.blender_card, self.voice_card, self.execution_card)):
            card.grid(row=row, column=0, sticky="ew", pady=5)
        GlowButton(self.blender_card, text="Reconnect", height=27, command=self.controller.reconnect_blender).grid(row=2, column=0, sticky="ew", padx=THEME.panel_padding, pady=(0, 12))

    def _send(self, message: str) -> None:
        text = message.strip()
        if not text or self.controller.busy:
            return
        self.command_input.clear()
        if text.startswith("/"):
            self._handle_slash_command(text)
            return
        self.conversation.add("user", text)
        self.status_label.configure(text="Thinking")
        self.controller.send(text)

    def _handle_slash_command(self, command: str) -> None:
        actions = {
            "/clear": lambda: self._clear_conversation(),
            "/blender": self.controller.reconnect_blender,
            "/focus": lambda: self.command_input.focus_set(),
        }
        action = actions.get(command.lower())
        if action:
            action()
            self.conversation.add("assistant", f"Command executed: `{command}`")
        else:
            self.conversation.add("assistant", "Available commands: `/clear`, `/blender`, `/focus`.")

    def _clear_conversation(self) -> None:
        for child in self.conversation.winfo_children():
            child.destroy()
        self.conversation.add("assistant", "Conversation view cleared. Your persisted project memory remains available.")

    def _drain_events(self) -> None:
        for event, payload in self.controller.drain():
            if event == "response":
                self.conversation.add("assistant", payload or "I couldn't complete that request. Please try again.")
            elif event in {"started", "status"} and isinstance(payload, dict):
                self._update_status(payload)
            elif event == "blender":
                message = (payload or {}).get("message", "Waiting for Blender…")
                self.blender_card.set_text("Connected" if (payload or {}).get("state") == "ONLINE" else "Waiting for Blender…")
                _ = message
        if self.winfo_exists():
            self.after(45, self._drain_events)

    def _poll_status(self) -> None:
        if not self.controller.busy:
            self.controller.snapshot()
        if self.winfo_exists():
            self.after(3500, self._poll_status)

    def _update_status(self, status: dict[str, Any]) -> None:
        self._last_status = status
        state = status.get("jarvis_status", "ready").lower()
        label = "Thinking" if state in {"thinking", "executing"} else "Ready"
        self.status_label.configure(text=label)
        project = status.get("project") or {}
        self.system_card.set_text(f"{label}\n{status.get('mode', 'CREATOR')} mode")
        self.memory_card.set_text(f"{len(self.app.memory.messages)} recent messages\n{project.get('name', 'No active project')}")
        blender_state = status.get("blender_state", "OFFLINE")
        self.blender_card.set_text("Connected" if blender_state == "ONLINE" else "Waiting for Blender…")
        voice = status.get("voice_status", {})
        self.voice_card.set_text("Listening" if voice.get("listening") else "Microphone ready" if voice.get("enabled") else "Microphone not connected")
        execution = self.app.memory.preferences.get("last_execution") or []
        self.execution_card.set_text(f"{len(execution)} planned actions\n{project.get('name', 'No active project')}")

    def _animate(self, phase: float) -> None:
        self._phase = phase
        state = self._last_status.get("jarvis_status", "ready").lower()
        visual = "thinking" if state in {"thinking", "executing"} or self.controller.busy else "ready"
        self.status_dot.set_state(visual, phase)
        self.orbit.draw(phase, visual)

    def run(self) -> None:
        """Enter the native event loop."""
        self.mainloop()

    def close(self) -> None:
        self._clock.stop()
        self.app.settings["window_geometry"] = self.geometry()
        self.app._save_settings()
        self.app.stop()
        self.destroy()
