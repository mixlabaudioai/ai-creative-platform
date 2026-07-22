"""Blender add-on module for receiving JSON commands over a local socket.

This module is designed to be used inside Blender as an add-on or copied into the
Blender Text Editor. When enabled, it starts a socket listener on 127.0.0.1:5000
and executes basic bpy operations for the supported commands.
"""

from __future__ import annotations

import json
import socket
import threading
from typing import Any

from blender.handlers import handle_command

HOST = "127.0.0.1"
PORT = 5000


class BlenderSocketListener:
    def __init__(self, host: str = HOST, port: int = PORT) -> None:
        self.host = host
        self.port = port
        self.thread: threading.Thread | None = None
        self.running = False

    def start(self) -> None:
        if self.thread and self.thread.is_alive():
            return
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((self.host, self.port))
            sock.listen(1)
            while self.running:
                try:
                    conn, _ = sock.accept()
                    with conn:
                        payload = conn.recv(65536)
                        if not payload:
                            continue
                        request = json.loads(payload.decode("utf-8"))
                        response = self._handle(request)
                        conn.sendall(json.dumps(response).encode("utf-8"))
                except (ConnectionResetError, OSError, json.JSONDecodeError):
                    continue

    def stop(self) -> None:
        self.running = False

    def _handle(self, request: dict[str, Any]) -> dict[str, Any]:
        action = str(request.get("action", "")).strip().lower()
        try:
            if action in {"create_cube", "create_scene", "scene_info", "add_lighting", "move_camera"}:
                import bpy

                if action == "create_cube":
                    bpy.ops.mesh.primitive_cube_add(size=2)
                    return {"status": "success", "data": {"object": "Cube", "message": "Cube created"}}
                if action == "create_scene":
                    bpy.ops.wm.read_homefile(app_template="", use_empty=True)
                    return {"status": "success", "data": {"scene": "Scene", "message": "Scene created"}}
                if action == "scene_info":
                    scene = bpy.context.scene
                    return {
                        "status": "success",
                        "data": {
                            "objects": len(scene.objects),
                            "cameras": len([obj for obj in scene.objects if obj.type == "CAMERA"]),
                            "lights": len([obj for obj in scene.objects if obj.type == "LIGHT"]),
                        },
                    }
                if action == "add_lighting":
                    bpy.ops.object.light_add(type="AREA", location=(0, 0, 5))
                    return {"status": "success", "data": {"light": "AreaLight", "message": "Lighting added"}}
                if action == "move_camera":
                    camera = bpy.data.objects.get("Camera")
                    if camera is not None:
                        camera.location = (0, -6, 4)
                        camera.rotation_euler = (1.0, 0.0, 0.0)
                    return {"status": "success", "data": {"camera": "Camera", "message": "Camera moved"}}

            if action in {"create_object", "apply_material", "create_light", "setup_camera"}:
                response = handle_command(request)
                return {"status": response.get("status", "error"), "data": {"result": response.get("result", "")}}
        except Exception as exc:  # pragma: no cover - used when Blender is unavailable
            return {"status": "error", "data": {"message": str(exc)}}

        return {"status": "error", "data": {"message": "Unsupported action"}}


listener = BlenderSocketListener()
