"""Optional voice I/O for the native assistant.

Voice dependencies are deliberately optional so text chat and Blender workflows
continue to work on machines without microphone libraries.
"""

from __future__ import annotations

import platform
import shutil
import subprocess
import threading
from dataclasses import dataclass
from typing import Callable


@dataclass
class VoiceStatus:
    enabled: bool
    listening: bool = False
    speaking: bool = False
    wake_phrase: str = "jarvis"
    last_error: str | None = None


class VoiceAssistant:
    def __init__(self, wake_phrase: str = "jarvis", recognizer: object | None = None):
        self.status = VoiceStatus(enabled=False, wake_phrase=wake_phrase.lower().strip() or "jarvis")
        self._recognizer = recognizer
        self._recognition_module = None
        self._load_recognition()

    def _load_recognition(self) -> None:
        if self._recognizer is not None:
            self.status.enabled = True
            return
        try:
            import speech_recognition as speech  # type: ignore
            self._recognition_module = speech
            self._recognizer = speech.Recognizer()
            self.status.enabled = True
        except ImportError:
            self.status.last_error = "Speech recognition is not installed. Text input remains available."

    def contains_wake_phrase(self, text: str) -> bool:
        normalized = (text or "").strip().lower()
        if normalized.startswith("hey "):
            normalized = normalized[4:].strip()
        return normalized == self.status.wake_phrase or normalized.startswith(f"{self.status.wake_phrase} ")

    def strip_wake_phrase(self, text: str) -> str:
        normalized = (text or "").strip()
        prefix = self.status.wake_phrase
        if normalized.lower() == prefix:
            return ""
        if normalized.lower().startswith(f"{prefix} "):
            return normalized[len(prefix):].strip()
        return normalized

    def listen_once(self, timeout: float = 3, phrase_time_limit: float = 12) -> str:
        if not self._recognizer or not self._recognition_module:
            raise RuntimeError(self.status.last_error or "Voice recognition is unavailable.")
        try:
            with self._recognition_module.Microphone() as source:
                self.status.listening = True
                audio = self._recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            self.status.listening = False
            return self._recognizer.recognize_google(audio)
        except Exception as exc:
            self.status.listening = False
            self.status.last_error = str(exc)
            raise

    def speak(self, text: str) -> bool:
        if not text or platform.system() != "Darwin" or not shutil.which("say"):
            return False
        try:
            self.status.speaking = True
            process = subprocess.Popen(["say", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            threading.Thread(target=self._finish_speaking, args=(process,), daemon=True).start()
            return True
        except OSError as exc:
            self.status.last_error = str(exc)
            return False

    def _finish_speaking(self, process: subprocess.Popen) -> None:
        process.wait()
        self.status.speaking = False

    def run_wake_loop(self, on_command: Callable[[str], str], stop_check: Callable[[], bool]) -> None:
        while not stop_check():
            try:
                transcript = self.listen_once()
            except Exception:
                continue
            if self.contains_wake_phrase(transcript):
                command = self.strip_wake_phrase(transcript)
                if command:
                    self.speak(on_command(command))
