"""Reusable glass widgets for the Jarvis desktop experience."""

from __future__ import annotations

import math
import tkinter as tk
from collections.abc import Callable

import customtkinter as ctk

from desktop.theme import THEME


class GlassPanel(ctk.CTkFrame):
    """A floating, softly lit panel with hover glow."""

    def __init__(self, master: object, **kwargs: object) -> None:
        color = kwargs.pop("fg_color", THEME.glass)
        super().__init__(master, corner_radius=THEME.radius, fg_color=color, border_width=0, **kwargs)
        self._base_color = color
        self.bind("<Enter>", self._enter, add=True)
        self.bind("<Leave>", self._leave, add=True)

    def _enter(self, _: object) -> None:
        self.configure(fg_color=THEME.glass_hover)

    def _leave(self, _: object) -> None:
        self.configure(fg_color=self._base_color)


class StatusDot(tk.Canvas):
    """Animated semantic status indicator, intentionally without alarm text."""

    COLORS = {"ready": THEME.green, "thinking": THEME.violet, "waiting": THEME.amber, "offline": THEME.red}

    def __init__(self, master: object, size: int = 14) -> None:
        super().__init__(master, width=size, height=size, bg=THEME.glass, highlightthickness=0)
        self._size = size
        self._state = "ready"

    def set_state(self, state: str, phase: float = 0.0) -> None:
        self._state = state if state in self.COLORS else "waiting"
        color = self.COLORS[self._state]
        radius = 4 + (math.sin(phase * 2) + 1 if self._state in {"ready", "thinking"} else 0)
        self.delete("all")
        center = self._size / 2
        self.create_oval(center - radius, center - radius, center + radius, center + radius, fill=color, outline="")


class GlowButton(ctk.CTkButton):
    """Compact blue-accent action control."""

    def __init__(self, master: object, **kwargs: object) -> None:
        super().__init__(master, corner_radius=16, fg_color=THEME.blue_dim, hover_color=THEME.blue, text_color=THEME.text, **kwargs)


class CommandInput(ctk.CTkTextbox):
    """Floating command palette input with terminal-style keyboard behavior."""

    def __init__(self, master: object, submit: Callable[[str], None]) -> None:
        super().__init__(master, height=58, corner_radius=THEME.input_radius, fg_color=THEME.glass_subtle, text_color=THEME.text, border_width=0, font=(THEME.font, 16), wrap="word")
        self._submit = submit
        self._placeholder = "Ask Jarvis anything…"
        self._placeholder_visible = False
        self._history: list[str] = []
        self._history_index = 0
        self.bind("<Return>", self._on_return)
        self.bind("<Shift-Return>", self._on_shift_return)
        self.bind("<Up>", self._history_up)
        self.bind("<Down>", self._history_down)
        self.bind("<Tab>", self._autocomplete)
        self.bind("<FocusIn>", self._hide_placeholder)
        self.bind("<FocusOut>", self._show_placeholder)
        self._show_placeholder()

    def value(self) -> str:
        return "" if self._placeholder_visible else self.get("1.0", "end-1c").strip()

    def clear(self) -> None:
        self.delete("1.0", "end")
        self._show_placeholder()

    def _on_return(self, _: object) -> str:
        text = self.value()
        if text:
            self._history.append(text)
            self._history = self._history[-40:]
            self._history_index = len(self._history)
            self._submit(text)
        return "break"

    def _on_shift_return(self, _: object) -> str:
        self._hide_placeholder()
        self.insert("insert", "\n")
        return "break"

    def _history_up(self, _: object) -> str | None:
        if not self._history:
            return None
        self._history_index = max(0, self._history_index - 1)
        self._replace(self._history[self._history_index])
        return "break"

    def _history_down(self, _: object) -> str | None:
        if not self._history:
            return None
        self._history_index = min(len(self._history), self._history_index + 1)
        self._replace(self._history[self._history_index] if self._history_index < len(self._history) else "")
        return "break"

    def _replace(self, text: str) -> None:
        self.delete("1.0", "end")
        self.insert("1.0", text)
        self._placeholder_visible = False

    def _autocomplete(self, _: object) -> str | None:
        """Complete built-in command palette verbs without obscuring the input."""
        value = self.value().lower()
        commands = ("/clear", "/blender", "/focus")
        match = next((command for command in commands if command.startswith(value)), None)
        if match:
            self._replace(match)
            return "break"
        return None

    def _show_placeholder(self, _: object | None = None) -> None:
        if not self.get("1.0", "end-1c").strip():
            self.insert("1.0", self._placeholder)
            self.configure(text_color=THEME.muted)
            self._placeholder_visible = True

    def _hide_placeholder(self, _: object | None = None) -> None:
        if self._placeholder_visible:
            self.delete("1.0", "end")
            self.configure(text_color=THEME.text)
            self._placeholder_visible = False


class OrbitCanvas(tk.Canvas):
    """A lightweight animated starfield and orbital Jarvis core."""

    def __init__(self, master: object) -> None:
        super().__init__(master, height=210, bg=THEME.space, highlightthickness=0)
        self._phase = 0.0
        self._state = "ready"

    def draw(self, phase: float, state: str) -> None:
        self._phase = phase
        self._state = state
        self.delete("all")
        width, height = max(self.winfo_width(), 600), max(self.winfo_height(), 210)
        cx, cy = width / 2, height * .48
        for index in range(80):
            angle = index * 2.399 + phase * .14
            radius = 30 + (index * 29) % int(width * .55)
            x, y = cx + math.cos(angle) * radius, cy + math.sin(angle * 1.21) * radius * .34
            size = 1 if index % 6 else 2
            self.create_oval(x - size, y - size, x + size, y + size, fill="#1B557C" if index % 5 else THEME.blue, outline="")
        color = THEME.violet if state == "thinking" else THEME.blue
        pulse = 2 + math.sin(phase * 2) * 4
        for factor, outline in ((1.1, "#12405E"), (.76, "#1D6A9B"), (.42, color)):
            radius = (54 + pulse) * factor
            self.create_oval(cx - radius, cy - radius * .58, cx + radius, cy + radius * .58, outline=outline, width=1)
        nucleus = 13 + pulse
        self.create_oval(cx - nucleus, cy - nucleus, cx + nucleus, cy + nucleus, fill="#D7F7FF", outline=color, width=2)


class ModuleRing(ctk.CTkFrame):
    """Interactive home ring inspired by Jarvis' spatial module interface."""

    MODULES = (
        ("Belinda", "◌", "Assistant"),
        ("Finance", "◈", "Accounts"),
        ("Calendar", "□", "Schedule"),
        ("Exercise", "◉", "Health"),
    )

    def __init__(self, master: object, select: Callable[[str], None]) -> None:
        super().__init__(master, height=410, fg_color="transparent", corner_radius=0)
        self.pack_propagate(False)
        self._select = select
        self.canvas = OrbitCanvas(self)
        self.canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.core = ctk.CTkButton(
            self,
            text="JARVIS\n\nSYSTEM ONLINE",
            font=(THEME.font, 15, "bold"),
            text_color=THEME.blue,
            fg_color="#0B2341",
            hover_color="#10365D",
            corner_radius=140,
            width=196,
            height=196,
            border_width=1,
            border_color=THEME.blue_dim,
            command=lambda: self._select("Belinda"),
        )
        self.core.place(relx=.5, rely=.5, anchor="center")
        self._cards: list[ctk.CTkButton] = []
        positions = ((.5, .12), (.87, .5), (.5, .88), (.13, .5))
        for (name, icon, _), (x, y) in zip(self.MODULES, positions, strict=True):
            button = ctk.CTkButton(
                self,
                text=f"{icon}\n{name.upper()}",
                font=(THEME.font, 11, "bold"),
                width=118,
                height=86,
                corner_radius=20,
                fg_color=THEME.glass,
                hover_color=THEME.glass_hover,
                border_width=1,
                border_color="#234669",
                command=lambda name=name: self._select(name),
            )
            button.place(relx=x, rely=y, anchor="center")
            self._cards.append(button)

    def draw(self, phase: float, state: str) -> None:
        self.canvas.draw(phase, state)


class AnimatedCard(GlassPanel):
    """Standard module card used for status and execution surfaces."""

    def __init__(self, master: object, title: str, **kwargs: object) -> None:
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.title = ctk.CTkLabel(self, text=title.upper(), text_color=THEME.blue, font=(THEME.font, 11, "bold"))
        self.title.grid(row=0, column=0, sticky="w", padx=THEME.panel_padding, pady=(14, 4))
        self.body = ctk.CTkLabel(self, text="", text_color=THEME.muted, justify="left", anchor="w", wraplength=220, font=(THEME.font, 12))
        self.body.grid(row=1, column=0, sticky="ew", padx=THEME.panel_padding, pady=(0, 14))

    def set_text(self, text: str) -> None:
        self.body.configure(text=text)


class ConversationView(ctk.CTkScrollableFrame):
    """Conversation renderer with styled code blocks and copy actions."""

    def __init__(self, master: object) -> None:
        super().__init__(master, corner_radius=THEME.radius, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)

    def add(self, role: str, content: str) -> None:
        row = self.grid_size()[1]
        user = role == "user"
        bubble = GlassPanel(self, fg_color="#123454" if user else THEME.glass)
        bubble.grid(row=row, column=0, sticky="e" if user else "w", padx=8, pady=7)
        ctk.CTkLabel(bubble, text="YOU" if user else "JARVIS", text_color=THEME.blue if user else THEME.green, font=(THEME.font, 10, "bold")).pack(anchor="w", padx=14, pady=(10, 2))
        self._render_content(bubble, content)
        self.after(10, lambda: self._parent_canvas.yview_moveto(1.0))

    def _render_content(self, parent: object, content: str) -> None:
        chunks = content.split("```")
        for index, chunk in enumerate(chunks):
            if not chunk:
                continue
            if index % 2:
                code = chunk.split("\n", 1)[-1]
                frame = ctk.CTkFrame(parent, fg_color="#07101E", corner_radius=12)
                frame.pack(fill="x", padx=14, pady=6)
                ctk.CTkLabel(frame, text=code, justify="left", anchor="w", font=(THEME.mono_font, 11), text_color="#BCE8FF").pack(side="left", padx=10, pady=8)
                GlowButton(frame, text="Copy", width=52, height=26, command=lambda code=code: self._copy(code)).pack(side="right", padx=8)
            else:
                ctk.CTkLabel(parent, text=chunk.strip(), justify="left", anchor="w", wraplength=650, text_color=THEME.text, font=(THEME.font, 14)).pack(anchor="w", padx=14, pady=(0, 10))

    def _copy(self, text: str) -> None:
        self.clipboard_clear()
        self.clipboard_append(text)
