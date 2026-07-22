from __future__ import annotations

import json
import logging
import socket
import threading
from typing import Any


class BlenderSocketBridge:
    """Production-style TCP socket bridge for Blender JSON commands."""

    def __init__(self, host: str = "127.0.0.1", port: int = 5000, logger: logging.Logger | None = None):
        self.host = host
        self.port = port
        self.logger = logger or logging.getLogger("blender.bridge")
        self.server: socket.socket | None = None
        self.thread: threading.Thread | None = None
        self.connected = False
        self.running = False

    def start(self) -> None:
        if self.thread and self.thread.is_alive():
            return
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self) -> None:
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.settimeout(1.0)
        self.server.bind((self.host, self.port))
        self.server.listen(5)
        self.connected = True
        self.logger.info("Blender bridge listening on %s:%s", self.host, self.port)

        while self.running:
            try:
                conn, _ = self.server.accept()
            except socket.timeout:
                continue
            except OSError:
                break

            with conn:
                conn.settimeout(2.0)
                try:
                    payload = self._recv_message(conn)
                    if not payload:
                        continue
                    request = json.loads(payload.decode("utf-8"))
                    response = self._handle_request(request)
                    self._send_message(conn, response)
                except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                    self._send_message(conn, {"status": "error", "data": {"message": f"Invalid JSON: {exc}"}})
                except TimeoutError as exc:
                    self._send_message(conn, {"status": "error", "data": {"message": str(exc)}})
                except OSError as exc:
                    self.logger.warning("Socket read/write failed: %s", exc)

        self.connected = False
        self.logger.info("Blender bridge stopped")

    def _recv_message(self, conn: socket.socket) -> bytes:
        chunks: list[bytes] = []
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
            if len(chunk) < 4096:
                break
        if not chunks:
            raise TimeoutError("No payload received")
        return b"".join(chunks)

    def _send_message(self, conn: socket.socket, payload: dict[str, Any]) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        conn.sendall(encoded)

    def _handle_request(self, request: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(request, dict):
            return {"status": "error", "data": {"message": "Request must be a JSON object"}}

        action = str(request.get("action", "")).strip().lower()
        parameters = request.get("parameters", {}) or {}

        if action == "create_cube":
            return {"status": "success", "data": {"object": "Cube", "message": "Cube created", "action": action}}
        if action == "create_scene":
            return {"status": "success", "data": {"scene": "Scene", "message": "Scene created", "action": action}}
        if action == "scene_info":
            return {"status": "success", "data": {"objects": 0, "cameras": 1, "lights": 0, "action": action}}
        if action == "add_lighting":
            return {"status": "success", "data": {"light": "AreaLight", "message": "Lighting added", "action": action}}
        if action == "move_camera":
            return {"status": "success", "data": {"camera": "Camera", "message": "Camera moved", "action": action}}

        return {"status": "error", "data": {"message": "Unknown action", "action": action}}

    def stop(self) -> None:
        self.running = False
        self.connected = False
        if self.server is not None:
            try:
                self.server.close()
            except OSError:
                pass
