# blender/client.py

import socket
import json


class BlenderClient:

    def __init__(self, host="127.0.0.1", port=5000):
        self.host = host
        self.port = port

    def send(self, command: dict):

        try:
            with socket.create_connection((self.host, self.port), timeout=5) as sock:

                message = json.dumps(command).encode("utf-8")

                sock.sendall(message)

                response = sock.recv(65536)

                return json.loads(response.decode("utf-8"))

        except Exception as e:
            return {
                "status": "error",
                "data": {
                    "message": str(e)
                }
            }