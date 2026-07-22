from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

from ai.agent import Agent
from ai.memory import Memory
from ai.modes import normalize_mode
from blender.controller import BlenderController
from config.settings import settings as runtime_settings
from voice.assistant import VoiceAssistant


class JarvisDesktopApp:
    """Minimal desktop wrapper around the existing Jarvis backend."""

    def __init__(self, root: str | None = None):
        self.root = Path(root or Path(__file__).resolve().parent.parent).resolve()
        self.desktop_dir = self.root / "desktop"
        self.desktop_dir.mkdir(parents=True, exist_ok=True)
        self._state_path = self.desktop_dir / "state.json"
        self._settings_path = self.desktop_dir / "settings.json"
        self.settings = self._load_settings()
        self.mode = normalize_mode(self.settings.get("mode", "CREATOR"))
        runtime_settings.AI_PROVIDER = self.settings.get("provider", runtime_settings.AI_PROVIDER)
        self.agent = Agent(memory_file=self.settings.get("memory_location") or str(self.root / "conversations" / "memory.json"))
        self.memory = self.agent.memory
        self.blender = BlenderController()
        self.blender.service.client.port = int(self.settings.get("blender_port", 5000))
        self.running = False
        self.status = "starting"
        self.warnings: list[str] = []
        self.last_error: str | None = None
        self.blender_state = "OFFLINE"
        self.blender_message = "Blender bridge is not connected."
        self.last_blender_command = "None"
        self.voice = VoiceAssistant(wake_phrase=self.settings.get("wake_phrase", "jarvis"))
        self._voice_stop = threading.Event()
        self._voice_thread: threading.Thread | None = None

    def start(self) -> None:
        if self.running:
            return
        self.running = True
        self.status = "starting"
        self._load_state()
        # Keep any in-memory setting changes made by the native UI before
        # startup. Reloading defaults here used to discard a selected
        # provider until the next launch.
        loaded_settings = self._load_settings()
        loaded_settings.update(self.settings)
        self.settings = loaded_settings
        self.mode = normalize_mode(self.settings.get("mode", self.mode))
        runtime_settings.AI_PROVIDER = self.settings.get("provider", runtime_settings.AI_PROVIDER)
        self._configure_memory()
        self._bootstrap()
        self._apply_runtime_settings()
        self._save_settings()
        self.status = "ready"
        self._save_state()
        self.start_voice()

    def stop(self) -> None:
        self.running = False
        self.status = "stopped"
        self._voice_stop.set()
        self._save_state()

    def _bootstrap(self) -> None:
        self.warnings = []
        self.last_error = None

        self._evaluate_memory()
        self._evaluate_provider()
        self._evaluate_blender()

        try:
            self.memory.add_user("desktop startup")
            self.memory.add_assistant("Desktop session started")
        except Exception as exc:
            self.warnings.append(f"Memory warning: {exc}")

    def _evaluate_memory(self) -> None:
        if getattr(self.memory, "load_error", False):
            self.warnings.append("Memory file could not be loaded. Starting with a fresh memory session.")

    def _evaluate_provider(self) -> None:
        provider = getattr(self.agent.llm.provider, "provider", None)
        provider_error = getattr(provider, "error", None)
        provider_choice = (self.settings.get("provider") or "auto").lower()

        if provider_choice == "gemini" and not runtime_settings.GEMINI_API_KEY:
            self.warnings.append("Gemini API key is not configured. Jarvis will use fallback responses.")
            return

        if provider_choice == "openai" and not runtime_settings.OPENAI_API_KEY:
            self.warnings.append("OpenAI API key is not configured. Jarvis will use fallback responses.")
            return

        if provider_error and provider_choice != "auto":
            self.warnings.append(provider_error)
        elif getattr(provider, "client", None) is None and provider_choice != "auto":
            self.warnings.append("AI provider is unavailable. Jarvis will use fallback responses.")

    def _evaluate_blender(self) -> None:
        try:
            result = self.blender.execute("scene_info")
        except Exception as exc:
            self.last_error = str(exc)
            self.warnings.append(f"Blender warning: {exc}")
            return

        if result.get("status") != "ok":
            message = result.get("data", {}).get("message", "Blender is disconnected.")
            self.last_error = message
            self.warnings.append(message)
            self.blender_state = "OFFLINE" if "connection failed" in message.lower() else "ERROR"
            self.blender_message = message
        else:
            self.blender_state = "ONLINE"
            self.blender_message = "Blender bridge is connected."

    def _configure_memory(self) -> None:
        memory_location = self.settings.get("memory_location") or str(self.root / "conversations" / "memory.json")
        if memory_location != getattr(self.agent.memory, "file", None):
            self.agent.memory = Memory(file_path=memory_location)
            self.memory = self.agent.memory

    def _apply_runtime_settings(self) -> None:
        runtime_settings.AI_PROVIDER = self.settings.get("provider", runtime_settings.AI_PROVIDER)
        self.blender.service.client.port = int(self.settings.get("blender_port", self.blender.service.client.port))

    def _load_settings(self) -> dict[str, Any]:
        if self._settings_path.exists():
            try:
                with self._settings_path.open("r", encoding="utf-8") as handle:
                    payload = json.load(handle)
                if isinstance(payload, dict):
                    return payload
            except Exception:
                return {}
        return {
            "mode": "CREATOR",
            "provider": "auto",
            "voice_enabled": True,
            "blender_port": 5000,
            "memory_location": str(self.root / "conversations" / "memory.json"),
            "theme": "dark",
            "wake_phrase": "jarvis",
            "window_geometry": "1120x760",
            "panel_layout": "command-center",
            "glass_opacity": 0.92,
            "orb_size": 250,
            "borderless": False,
        }

    def _save_settings(self) -> None:
        self.settings.update(
            {
                "mode": self.mode,
                "provider": self.settings.get("provider", "auto"),
                "blender_port": self.settings.get("blender_port", 5000),
                "memory_location": self.settings.get("memory_location") or str(self.root / "conversations" / "memory.json"),
                "wake_phrase": self.voice.status.wake_phrase,
                "voice_enabled": bool(self.settings.get("voice_enabled", True)),
                "theme": self.settings.get("theme", "dark"),
                "window_geometry": self.settings.get("window_geometry", "1120x760"),
                "panel_layout": self.settings.get("panel_layout", "command-center"),
                "glass_opacity": float(self.settings.get("glass_opacity", 0.92)),
                "orb_size": int(self.settings.get("orb_size", 250)),
                "borderless": bool(self.settings.get("borderless", False)),
            }
        )
        self.desktop_dir.mkdir(parents=True, exist_ok=True)
        with self._settings_path.open("w", encoding="utf-8") as handle:
            json.dump(self.settings, handle, indent=2)

    def _load_state(self) -> None:
        if self._state_path.exists():
            try:
                with self._state_path.open("r", encoding="utf-8") as handle:
                    payload = json.load(handle)
                self.mode = payload.get("mode", self.mode)
                self.status = payload.get("status", self.status)
            except Exception:
                return

    def _save_state(self) -> None:
        self._state_path.parent.mkdir(parents=True, exist_ok=True)
        with self._state_path.open("w", encoding="utf-8") as handle:
            json.dump({"mode": self.mode, "status": self.status}, handle, indent=2)

    def send_message(self, message: str) -> str:
        if not self.running:
            self.start()
        self.status = "thinking"
        try:
            if self.mode != "QUICK" and self.agent._is_creative_scene_request(message):
                self.status = "executing"
            response = self.agent.process(message, mode=self.mode)
            self.voice.speak(response)
            return response
        except Exception as exc:
            self.last_error = str(exc)
            self.warnings.append("Assistant request could not be completed.")
            return "I couldn't complete that request right now. Please try again in a moment."
        finally:
            self.status = "ready"

    def start_voice(self) -> None:
        if not self.settings.get("voice_enabled", True) or not self.voice.status.enabled or self._voice_thread and self._voice_thread.is_alive():
            return
        self._voice_stop.clear()
        self._voice_thread = threading.Thread(
            target=self.voice.run_wake_loop,
            args=(self.send_message, self._voice_stop.is_set),
            daemon=True,
        )
        self._voice_thread.start()

    def get_status(self) -> dict[str, Any]:
        blender_result = self._probe_blender()
        blender_status = self.blender_state.lower()
        return {
            "status": self.status,
            "mode": self.mode,
            "jarvis_status": self.status,
            "blender_status": blender_status,
            "memory_loaded": bool(self.memory.messages) or bool(getattr(self.memory, "load_error", False) is False),
            "warnings": self.warnings,
            "ui_message": self._ui_message(),
            "provider": self.settings.get("provider", "gemini"),
            "memory_location": self.memory.file,
            "blender_error": None,
            "blender_state": self.blender_state,
            "blender_message": self.blender_message,
            "last_blender_command": self.last_blender_command,
            "voice_status": {
                "enabled": self.voice.status.enabled,
                "listening": self.voice.status.listening,
                "speaking": self.voice.status.speaking,
                "wake_phrase": self.voice.status.wake_phrase,
                "error": self.voice.status.last_error,
            },
            "project": self.memory.last_project(),
            "scene_plan": self.memory.preferences.get("last_scene_plan"),
            "recent_commands": self.memory.recent_commands[-10:],
        }

    def reconnect_blender(self) -> dict[str, Any]:
        """Re-check the bridge and return a UI-safe connection result."""
        result = self._probe_blender()
        self.last_blender_command = "scene_info (reconnect)"
        if result.get("status") == "ok":
            self.blender_state = "ONLINE"
            self.blender_message = "Blender bridge is connected."
        else:
            self.blender_message = result.get("data", {}).get("message", "Blender bridge is offline.")
            self.blender_state = "OFFLINE" if "connection failed" in self.blender_message.lower() else "ERROR"
        return {"state": self.blender_state, "message": self.blender_message}

    def _probe_blender(self) -> dict[str, Any]:
        """Probe Blender without leaking bridge or JSON details to the UI."""
        try:
            result = self.blender.execute("scene_info")
        except Exception as exc:
            self.last_error = str(exc)
            self.blender_state = "OFFLINE"
            self.blender_message = "Waiting for Blender…"
            return {"status": "error", "data": {}}
        if result.get("status") == "ok":
            self.blender_state = "ONLINE"
            self.blender_message = "Blender bridge is connected."
        else:
            self.blender_state = "OFFLINE"
            self.blender_message = "Waiting for Blender…"
        return result

    def _ui_message(self) -> str:
        if self.warnings:
            return "; ".join(self.warnings)
        if self.status == "ready":
            return "Jarvis is ready."
        return "Jarvis is starting."
