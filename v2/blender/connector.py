from __future__ import annotations

import json
import socket
from typing import Any


class BlenderConnector:
    """Connector used by the service layer to talk to the Blender socket bridge."""

    def __init__(self, host: str = "127.0.0.1", port: int = 5000):
        self.host = host
        self.port = port
        self.last_error: str | None = None

    def send(self, command: dict[str, Any]) -> dict[str, Any]:
        try:
            if not isinstance(command, dict) or not command.get("action"):
                return {"status": "error", "data": {"message": "Invalid Blender command payload."}}
            with socket.create_connection((self.host, self.port), timeout=2) as sock:
                payload = json.dumps(command).encode("utf-8")
                sock.sendall(payload)
                sock.shutdown(socket.SHUT_WR)
                response = sock.recv(65536)
                payload = json.loads(response.decode("utf-8"))
                if not isinstance(payload, dict) or payload.get("status") not in {"ok", "error", "success"}:
                    return {"status": "error", "data": {"message": "Blender returned an invalid response."}}
                self.last_error = None
                return payload
        except OSError as exc:
            self.last_error = f"Unable to reach Blender on {self.host}:{self.port}."
            return {"status": "error", "data": {"message": f"Blender connection failed: {exc}"}}
        except json.JSONDecodeError as exc:
            self.last_error = "Blender returned malformed JSON."
            return {"status": "error", "data": {"message": f"Blender returned invalid JSON: {exc}"}}
