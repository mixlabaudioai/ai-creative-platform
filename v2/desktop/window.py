"""Native CustomTkinter implementation of the supplied spatial Jarvis UI."""

from __future__ import annotations

from datetime import datetime
import tkinter as tk
from typing import Any

import customtkinter as ctk

from calendar.store import CalendarStore
from desktop.animations import AnimationClock
from desktop.app import JarvisDesktopApp
from desktop.controller import DesktopController
from desktop.theme import THEME
from desktop.widgets import CommandInput, ConversationView, GlowButton, GlassPanel, OrbitCanvas, StatusDot
from finance.store import FinanceStore

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class JarvisWindow(ctk.CTk):
    """A three-state spatial interface: core, home, and focused app window."""

    APPS = (
        ("assistant", "◌", "Belinda"),
        ("finance", "◈", "Finance"),
        ("calendar", "□", "Calendar"),
        ("exercise", "◉", "Exercise"),
        ("weather", "☼", "Weather"),
        ("messages", "✦", "Messages"),
    )

    def __init__(self, app: JarvisDesktopApp | None = None) -> None:
        super().__init__()
        self.root = self  # Compatibility with the original Tk wrapper.
        self.app = app or JarvisDesktopApp(root=".")
        self.controller = DesktopController(self.app)
        self.finance = FinanceStore()
        self.calendar = CalendarStore()
        self._screen = "orb"
        self._last_status: dict[str, Any] = {}
        self._active_app: str | None = None
        self._clock = AnimationClock(self, THEME.animation_ms)
        self._build_window()
        self._build_scene()
        self._clock.add(self._animate)
        self._clock.start()
        self.after(45, self._drain_events)
        self.after(2500, self._poll_status)
        self.after(250, self._update_clock)
        self.controller.start()

    def _build_window(self) -> None:
        self.title("Jarvis — Personal AI Interface")
        self.geometry(self.app.settings.get("window_geometry", "1120x780"))
        self.minsize(760, 560)
        self.configure(fg_color=THEME.space)
        if self.app.settings.get("borderless", False):
            self.overrideredirect(True)
        self.protocol("WM_DELETE_WINDOW", self.close)
        try:
            self.wm_attributes("-alpha", float(self.app.settings.get("glass_opacity", 0.96)))
        except tk.TclError:
            pass
        try:
            self.wm_attributes("-transparent", THEME.space)
        except tk.TclError:
            pass
        self.bind("<Escape>", self._escape)
        self.bind("<Command-k>", self._show_assistant)
        self.bind("<Control-k>", self._show_assistant)

    def _build_scene(self) -> None:
        self.stage = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.stage.pack(fill="both", expand=True)
        self._build_orb_screen()
        self._build_home_screen()
        self._build_overlay()
        self._show_orb()

    def _build_orb_screen(self) -> None:
        self.orb_screen = ctk.CTkFrame(self.stage, fg_color="transparent", corner_radius=0)
        self.orb_canvas = OrbitCanvas(self.orb_screen)
        self.orb_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.orb_button = ctk.CTkButton(
            self.orb_screen,
            text="JARVIS\n\nTAP THE CORE TO BEGIN",
            font=(THEME.font, 17, "bold"),
            text_color=THEME.blue,
            fg_color="#0B2341",
            hover_color="#103B63",
            corner_radius=160,
            width=250,
            height=250,
            border_width=1,
            border_color=THEME.blue_dim,
            command=self._show_home,
        )
        self.orb_button.place(relx=.5, rely=.46, anchor="center")
        self.orb_hint = GlassPanel(self.orb_screen, fg_color="#0B1426")
        self.orb_hint.place(relx=.5, rely=.75, anchor="center")
        ctk.CTkLabel(self.orb_hint, text="Tap the core to begin", text_color=THEME.muted, font=(THEME.font, 12, "bold")).pack(padx=24, pady=10)

    def _build_home_screen(self) -> None:
        self.home_screen = ctk.CTkFrame(self.stage, fg_color="transparent", corner_radius=0)
        topbar = GlassPanel(self.home_screen, fg_color="#0D1A2D")
        topbar.place(relx=.5, rely=.12, anchor="center", relwidth=.54)
        mini_orb = GlowButton(topbar, text="●", width=42, height=42, corner_radius=21, command=self._show_orb)
        mini_orb.grid(row=0, column=0, rowspan=2, padx=(16, 12), pady=12)
        self.greeting = ctk.CTkLabel(topbar, text="Good evening", text_color=THEME.text, font=(THEME.font, 15, "bold"))
        self.greeting.grid(row=0, column=1, sticky="w", padx=(0, 25), pady=(12, 0))
        self.clock = ctk.CTkLabel(topbar, text="", text_color=THEME.muted, font=(THEME.mono_font, 11))
        self.clock.grid(row=1, column=1, sticky="w", padx=(0, 25), pady=(0, 12))
        self.status_dot = StatusDot(topbar)
        self.status_dot.grid(row=0, column=2, rowspan=2, padx=(5, 6))
        self.status_label = ctk.CTkLabel(topbar, text="Starting", text_color=THEME.muted, font=(THEME.font, 11))
        self.status_label.grid(row=0, column=3, rowspan=2, padx=(0, 16))

        self.tile_grid = ctk.CTkFrame(self.home_screen, fg_color="transparent")
        self.tile_grid.place(relx=.5, rely=.52, anchor="center", relwidth=.62)
        for column in range(3):
            self.tile_grid.grid_columnconfigure(column, weight=1)
        for index, (key, icon, label) in enumerate(self.APPS):
            tile = ctk.CTkButton(
                self.tile_grid,
                text=f"{icon}\n{label.upper()}",
                font=(THEME.font, 12, "bold"),
                text_color=THEME.text,
                fg_color=THEME.glass,
                hover_color=THEME.glass_hover,
                corner_radius=THEME.radius,
                border_width=1,
                border_color="#224563",
                height=124,
                command=lambda key=key: self._open_app(key),
            )
            tile.grid(row=index // 3, column=index % 3, sticky="nsew", padx=12, pady=12)

    def _build_overlay(self) -> None:
        self.overlay = GlassPanel(self.stage, fg_color="#0B1729")
        self.overlay.grid_columnconfigure(0, weight=1)
        header = ctk.CTkFrame(self.overlay, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))
        header.grid_columnconfigure(1, weight=1)
        GlowButton(header, text="‹ Back", width=78, height=31, command=self._close_app).grid(row=0, column=0, sticky="w")
        self.overlay_title = ctk.CTkLabel(header, text="", text_color=THEME.text, font=(THEME.font, 16, "bold"))
        self.overlay_title.grid(row=0, column=1)
        self.overlay_body = ctk.CTkFrame(self.overlay, fg_color="transparent")
        self.overlay_body.grid(row=1, column=0, sticky="nsew", padx=28, pady=(4, 28))
        self.overlay.grid_rowconfigure(1, weight=1)

    def _show_orb(self) -> None:
        self._screen = "orb"
        self.overlay.place_forget()
        self.home_screen.place_forget()
        self.orb_screen.place(relx=0, rely=0, relwidth=1, relheight=1)

    def _show_home(self) -> None:
        self._screen = "home"
        self.overlay.place_forget()
        self.orb_screen.place_forget()
        self.home_screen.place(relx=0, rely=0, relwidth=1, relheight=1)

    def _show_assistant(self, _: object | None = None) -> str:
        self._open_app("assistant")
        return "break"

    def _open_app(self, key: str) -> None:
        self._active_app = key
        self._screen = "window"
        self.home_screen.place_forget()
        self.orb_screen.place_forget()
        for child in self.overlay_body.winfo_children():
            child.destroy()
        title = next(label for app_key, _, label in self.APPS if app_key == key)
        self.overlay_title.configure(text=title.upper())
        self.overlay.place(relx=.5, rely=.5, anchor="center", relwidth=.82, relheight=.80)
        renderers = {
            "assistant": self._render_assistant,
            "finance": self._render_finance,
            "calendar": self._render_calendar,
            "exercise": self._render_exercise,
            "weather": self._render_weather,
            "messages": self._render_messages,
        }
        renderers[key]()

    def _close_app(self) -> None:
        self._active_app = None
        self._show_home()

    def _render_assistant(self) -> None:
        self.overlay_body.grid_rowconfigure(0, weight=1)
        self.overlay_body.grid_columnconfigure(0, weight=1)
        self.conversation = ConversationView(self.overlay_body)
        self.conversation.grid(row=0, column=0, sticky="nsew", pady=(0, 12))
        self.conversation.add("assistant", "Welcome back. What would you like to create?")
        composer = GlassPanel(self.overlay_body, fg_color="#0D1A2D")
        composer.grid(row=1, column=0, sticky="ew")
        composer.grid_columnconfigure(0, weight=1)
        self.command_input = CommandInput(composer, self._send)
        self.command_input.grid(row=0, column=0, sticky="ew", padx=(10, 8), pady=10)
        GlowButton(composer, text="Send", width=76, height=40, command=lambda: self._send(self.command_input.value())).grid(row=0, column=1, padx=(0, 10), pady=10)
        self.command_input.focus_set()

    def _render_finance(self) -> None:
        data = self.finance.summary()
        watchlist = ", ".join(data.get("watchlist", [])) or "No symbols saved"
        self._render_information("Finance", (("Watchlist", watchlist), ("Notes", str(len(data.get("notes", [])))), ("Goals", str(len(data.get("goals", []))))), "Your finance data is stored locally and ready for live provider connections.")

    def _render_calendar(self) -> None:
        events = self.calendar.events()
        lines = "\n".join(f"• {event.get('date', '')}  {event.get('title', 'Untitled')}" for event in events[:8]) or "No upcoming events."
        self._render_information("Calendar", (("Events", str(len(events))),), lines)

    def _render_exercise(self) -> None:
        self._render_information("Exercise", (("Activity", "No connected tracker"),), "Connect an activity provider when you are ready. Jarvis will keep this module separate from your creative workspace.")

    def _render_weather(self) -> None:
        self._render_information("Weather", (("Location", "Not configured"),), "Set a weather location and provider to display live conditions here.")

    def _render_messages(self) -> None:
        self._render_information("Messages", (("Inbox", "No connected account"),), "Connect a mail or messaging provider to bring priority conversations into Jarvis.")

    def _render_information(self, title: str, stats: tuple[tuple[str, str], ...], body: str) -> None:
        row = ctk.CTkFrame(self.overlay_body, fg_color="transparent")
        row.pack(fill="x", pady=(6, 20))
        for label, value in stats:
            panel = GlassPanel(row, fg_color="#0D1A2D")
            panel.pack(side="left", fill="both", expand=True, padx=6)
            ctk.CTkLabel(panel, text=label.upper(), text_color=THEME.muted, font=(THEME.font, 10, "bold")).pack(anchor="w", padx=16, pady=(14, 2))
            ctk.CTkLabel(panel, text=value, text_color=THEME.blue, font=(THEME.mono_font, 15)).pack(anchor="w", padx=16, pady=(0, 14))
        panel = GlassPanel(self.overlay_body, fg_color="#0D1A2D")
        panel.pack(fill="both", expand=True, padx=6)
        ctk.CTkLabel(panel, text=body, text_color=THEME.text, justify="left", anchor="nw", wraplength=620, font=(THEME.font, 15)).pack(fill="both", expand=True, padx=20, pady=20)

    def _send(self, message: str) -> None:
        text = message.strip()
        if not text or self.controller.busy or not hasattr(self, "conversation"):
            return
        self.command_input.clear()
        self.conversation.add("user", text)
        self.status_label.configure(text="Thinking")
        self.controller.send(text)

    def _drain_events(self) -> None:
        for event, payload in self.controller.drain():
            if event == "response" and self._active_app == "assistant" and hasattr(self, "conversation"):
                self.conversation.add("assistant", payload or "I couldn't complete that request. Please try again.")
            elif event in {"started", "status"} and isinstance(payload, dict):
                self._update_status(payload)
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
        self.status_label.configure(text="Thinking" if state in {"thinking", "executing"} else "Ready")

    def _update_clock(self) -> None:
        now = datetime.now()
        hour = now.hour
        greeting = "Still up late" if hour < 5 else "Good morning" if hour < 12 else "Good afternoon" if hour < 18 else "Good evening"
        self.greeting.configure(text=greeting)
        self.clock.configure(text=now.strftime("%H:%M:%S"))
        if self.winfo_exists():
            self.after(1000, self._update_clock)

    def _animate(self, phase: float) -> None:
        state = self._last_status.get("jarvis_status", "ready").lower()
        visual = "thinking" if state in {"thinking", "executing"} or self.controller.busy else "ready"
        self.orb_canvas.draw(phase, visual)
        self.status_dot.set_state(visual, phase)

    def _escape(self, _: object) -> str:
        if self._screen == "window":
            self._close_app()
        elif self._screen == "home":
            self._show_orb()
        return "break"

    def run(self) -> None:
        self.mainloop()

    def close(self) -> None:
        self._clock.stop()
        self.app.settings["window_geometry"] = self.geometry()
        self.app._save_settings()
        self.app.stop()
        self.destroy()
