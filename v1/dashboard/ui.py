"""CustomTkinter presentation layer for the desktop assistant."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox
from typing import Callable

import customtkinter as ctk

from v1.ai.chat import ChatService
from v1.ai.config import Settings
from v1.ai.logger import get_logger
from v1.ai.models import Message

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
logger = get_logger(__name__)


class ChatWindow(ctk.CTk):
    """Responsive ChatGPT-style desktop chat interface."""

    def __init__(self, chat_service: ChatService, settings: Settings) -> None:
        super().__init__()
        self._chat_service = chat_service
        self._settings = settings
        self._busy = False
        self.title("AI Blender Assistant")
        self.geometry("1080x760")
        self.minsize(780, 540)
        self.configure(fg_color=("#f6f7fb", "#15171d"))
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self._build_menu()
        self._build_layout()
        self._render_history()

    def _build_menu(self) -> None:
        menu = tk.Menu(self)
        conversation_menu = tk.Menu(menu, tearoff=False)
        conversation_menu.add_command(label="New conversation", command=self.new_conversation)
        conversation_menu.add_command(label="Clear conversation", command=self.clear_conversation)
        menu.add_cascade(label="Conversation", menu=conversation_menu)
        settings_menu = tk.Menu(menu, tearoff=False)
        settings_menu.add_command(label="Settings", command=self.show_settings)
        menu.add_cascade(label="Settings", menu=settings_menu)
        self.configure(menu=menu)

    def _build_layout(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(self, width=225, corner_radius=0, fg_color=("#eceef5", "#1e2028"))
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        ctk.CTkLabel(sidebar, text="AI Blender\nAssistant", font=ctk.CTkFont(size=22, weight="bold"), justify="left").pack(anchor="w", padx=22, pady=(28, 22))
        ctk.CTkButton(sidebar, text="＋ New conversation", command=self.new_conversation, height=40).pack(fill="x", padx=16)
        ctk.CTkButton(sidebar, text="Clear conversation", command=self.clear_conversation, height=36, fg_color="transparent", border_width=1).pack(fill="x", padx=16, pady=10)
        self._memory_label = ctk.CTkLabel(sidebar, text="Memory: 0 messages", anchor="w", text_color=("#5b6070", "#aab0c0"))
        self._memory_label.pack(side="bottom", fill="x", padx=20, pady=24)

        content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_rowconfigure(1, weight=1)
        content.grid_columnconfigure(0, weight=1)
        header = ctk.CTkFrame(content, height=68, corner_radius=0, fg_color=("#ffffff", "#1b1d24"))
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        ctk.CTkLabel(header, text="New conversation", font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=26, pady=20)
        self._status = ctk.CTkLabel(header, text="● Ready", text_color="#42b883")
        self._status.pack(side="right", padx=24)
        ctk.CTkLabel(header, text=f"{self._settings.model_name}", text_color=("#6d7483", "#aeb5c4")).pack(side="right", padx=15)

        self._messages = ctk.CTkScrollableFrame(content, corner_radius=0, fg_color="transparent")
        self._messages.grid(row=1, column=0, sticky="nsew", padx=20, pady=12)
        self._messages.grid_columnconfigure(0, weight=1)

        composer = ctk.CTkFrame(content, fg_color=("#ffffff", "#22252e"), corner_radius=14)
        composer.grid(row=2, column=0, sticky="ew", padx=24, pady=(8, 22))
        composer.grid_columnconfigure(0, weight=1)
        self._input = ctk.CTkTextbox(composer, height=78, wrap="word", border_width=0)
        self._input.grid(row=0, column=0, sticky="ew", padx=(14, 8), pady=10)
        self._input.bind("<Control-Return>", self._on_send_shortcut)
        self._send_button = ctk.CTkButton(composer, text="Send", width=82, height=38, command=self.send_message)
        self._send_button.grid(row=0, column=1, padx=(0, 14), pady=10)

    def _on_send_shortcut(self, _: object) -> str:
        self.send_message()
        return "break"

    def _render_history(self) -> None:
        for child in self._messages.winfo_children():
            child.destroy()
        messages = self._chat_service.memory.get_messages()
        if not messages:
            ctk.CTkLabel(self._messages, text="How can I help you create today?", font=ctk.CTkFont(size=19, weight="bold"), text_color=("#697080", "#aeb5c4")).grid(row=0, column=0, pady=80)
        for message in messages:
            self._add_message(message)
        self._memory_label.configure(text=f"Memory: {len(messages)} messages")
        self.after(30, self._scroll_to_end)

    def _add_message(self, message: Message) -> None:
        user = message.role == "user"
        row = self._messages.grid_size()[1]
        bubble = ctk.CTkFrame(self._messages, fg_color=("#dce9ff", "#28466f") if user else ("#ffffff", "#252832"), corner_radius=14)
        bubble.grid(row=row, column=0, sticky="e" if user else "w", padx=8, pady=7)
        ctk.CTkLabel(bubble, text="You" if user else "Assistant", font=ctk.CTkFont(size=12, weight="bold"), text_color=("#4b5a75", "#a9c7f5")).pack(anchor="w", padx=15, pady=(10, 2))
        ctk.CTkLabel(bubble, text=message.content, justify="left", wraplength=650, anchor="w").pack(anchor="w", padx=15, pady=(0, 10))

    def send_message(self) -> None:
        if self._busy:
            return
        text = self._input.get("1.0", "end").strip()
        if not text:
            return
        self._input.delete("1.0", "end")
        self._busy = True
        self._send_button.configure(state="disabled")
        self._status.configure(text="● Thinking…", text_color="#e9a23b")
        self._render_history()
        threading.Thread(target=self._send_in_background, args=(text,), daemon=True).start()

    def _send_in_background(self, text: str) -> None:
        try:
            self._chat_service.send(text)
        except Exception as error:  # Final UI boundary: never crash a GUI worker.
            logger.exception("Unexpected chat worker failure: %s", error)
        self.after(0, self._complete_send)

    def _complete_send(self) -> None:
        self._busy = False
        self._send_button.configure(state="normal")
        self._status.configure(text="● Ready", text_color="#42b883")
        self._render_history()

    def clear_conversation(self) -> None:
        if messagebox.askyesno("Clear conversation", "Delete the current conversation history?"):
            self._chat_service.clear()
            self._render_history()

    def new_conversation(self) -> None:
        self.clear_conversation()

    def show_settings(self) -> None:
        window = ctk.CTkToplevel(self)
        window.title("Settings")
        window.geometry("410x250")
        window.transient(self)
        ctk.CTkLabel(window, text="Application settings", font=ctk.CTkFont(size=20, weight="bold")).pack(anchor="w", padx=24, pady=(24, 14))
        for label, value in (("Model", self._settings.model_name), ("Temperature", str(self._settings.temperature)), ("History limit", str(self._settings.max_history)), ("Conversation file", str(self._chat_service.memory.file_path))):
            ctk.CTkLabel(window, text=f"{label}: {value}", justify="left", wraplength=360).pack(anchor="w", padx=24, pady=4)
        ctk.CTkLabel(window, text="Change these values in .env, then restart the app.", text_color=("#667085", "#a7afbf")).pack(anchor="w", padx=24, pady=(14, 0))

    def _scroll_to_end(self) -> None:
        self._messages._parent_canvas.yview_moveto(1.0)
