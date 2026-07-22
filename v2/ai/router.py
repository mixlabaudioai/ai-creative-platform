# v2/ai/router.py

class Router:

    def route(self, prompt: str):

        command = prompt.lower()

        if "blender" in command:
            return "blender"

        if "finance" in command:
            return "finance"

        if "meta" in command:
            return "meta"

        return "chat"