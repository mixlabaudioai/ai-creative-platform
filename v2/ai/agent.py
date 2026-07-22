from ai.execution_plan import ExecutionPlanner
from ai.llm import LLM
from ai.memory import Memory
from ai.modes import CREATOR, DIRECTOR, QUICK, normalize_mode
from ai.personality import SYSTEM_PROMPT
from ai.planner import ScenePlanner
from ai.scene_generator import SceneGenerator
from ai.styles import StyleLibrary
from tools.registry import ToolRegistry


class AgentUnavailableError(RuntimeError):
    pass


class Agent:
    """Coordinate memory, language model response generation, and tool execution."""

    def __init__(self, memory_file: str | None = None):
        self.llm = LLM()
        self.memory = Memory(file_path=memory_file)
        self.tools = ToolRegistry()
        self.planner = ScenePlanner()
        self.scene_generator = SceneGenerator(planner=self.planner, style_library=StyleLibrary())
        self.execution_planner = ExecutionPlanner()
        self.mode = CREATOR

    def process(self, message: str, mode: str | None = None) -> str:
        self.mode = normalize_mode(mode or self.mode)
        self.memory.record_command(message)
        if message.lower().strip().startswith("remember this style"):
            from ai.styles import StyleLibrary
            style = StyleLibrary().detect_style(message)
            self.memory.remember_style(style)
            response = f"I’ll remember {style} as a favorite style."
            self.memory.add_user(message)
            self.memory.add_assistant(response)
            return response
        self.memory.add_user(message)
        conversation = self.memory.get_conversation()

        tool_result = self._maybe_run_tool(message)
        if tool_result is not None:
            self.memory.add_assistant(tool_result["content"])
            return tool_result["content"]

        if self._is_creative_scene_request(message) and self.mode != QUICK:
            if self._is_continuation_request(message):
                previous_plan = self.memory.preferences.get("last_scene_plan") or {}
                previous_style = self.memory.preferences.get("last_style") or self.memory.styles[-1] if self.memory.styles else None
                previous_assets = self.memory.preferences.get("last_assets") or []
                generated = self.scene_generator.iterate_scene(message)
                plan = dict(previous_plan)
                plan.setdefault("objects", previous_plan.get("objects") or [])
                plan.setdefault("materials", previous_plan.get("materials") or [])
                plan.setdefault("lighting", previous_plan.get("lighting") or [])
                plan.setdefault("camera", previous_plan.get("camera") or {"shot": "medium shot"})
                if previous_style:
                    plan["style"] = previous_style
                if "darker" in message.lower() or "dark" in message.lower():
                    plan["lighting"] = [*(plan.get("lighting") or []), "darker atmosphere"]
                if "detail" in message.lower():
                    plan["objects"] = [*(plan.get("objects") or []), "environmental props"]
                    plan["materials"] = [*(plan.get("materials") or []), "weathered texture"]
                intro = self._build_intro(plan, message)
                self.memory.record_scene(plan)
                self.memory.record_project(plan.get("scene_type", "scene"), plan)
                self.memory.update_scene_context({"plan": plan, "style": plan.get("style"), "asset": {"name": previous_assets[0]} if previous_assets else None})
                execution = self.execution_planner.build(plan, style=plan.get("style"), assets=previous_assets)
                blender_commands = self.execution_planner.build_blender_commands(plan, style=plan.get("style"), assets=previous_assets)
                self.memory.update_execution(execution)
                self.memory.update_authoring_state(
                    generated_objects=[item.get("parameters", {}).get("name") for item in blender_commands if item.get("action") == "create_object"],
                    materials_used=[item.get("parameters", {}).get("name") for item in blender_commands if item.get("action") == "apply_material"],
                    camera_setup=next((item.get("parameters", {}) for item in blender_commands if item.get("action") == "create_camera"), {}),
                    lighting_setup=[item.get("parameters", {}).get("name") for item in blender_commands if item.get("action") == "create_light"],
                )
                detail_note = "Adding detail to the scene." if "detail" in message.lower() else "Updating the current scene."
                self.memory.add_assistant(f"{intro}\n\n{detail_note}")
                return self._execute_scene_plan(execution, {"plan": plan, "style": plan.get("style")}, f"{intro}\n\n{detail_note}")

            generated = self.scene_generator.generate(message)
            plan = generated["plan"]
            intro = self._build_intro(plan, message)
            self.memory.record_scene(plan)
            self.memory.record_project(plan.get("scene_type", "scene"), plan)
            self.memory.update_scene_context(generated)
            execution = self.execution_planner.build(plan, style=generated["style"], assets=[generated["asset"]["name"]] if generated.get("asset") else [])
            blender_commands = self.execution_planner.build_blender_commands(plan, style=generated["style"], assets=[generated["asset"]["name"]] if generated.get("asset") else [])
            self.memory.update_execution(execution)
            self.memory.update_authoring_state(
                generated_objects=[item.get("parameters", {}).get("name") for item in blender_commands if item.get("action") == "create_object"],
                materials_used=[item.get("parameters", {}).get("name") for item in blender_commands if item.get("action") == "apply_material"],
                camera_setup=next((item.get("parameters", {}) for item in blender_commands if item.get("action") == "create_camera"), {}),
                lighting_setup=[item.get("parameters", {}).get("name") for item in blender_commands if item.get("action") == "create_light"],
            )
            self.memory.add_assistant(f"{intro}\n\nPlanning execution for the scene.")
            return self._execute_scene_plan(execution, generated, intro)

        plan = self.planner.plan(message, self.memory) if self.mode != QUICK else {
            "scene_type": "command",
            "style": "direct",
            "objects": [],
            "materials": [],
            "lighting": [],
            "camera": {},
        }
        intro = self._build_intro(plan, message)
        self.memory.record_scene(plan)

        prompt = f"""
{SYSTEM_PROMPT}

Conversation history:
{conversation}

User:
{message}

Creative plan:
{self.planner.summarize(plan)}

Available tools:
{self.tools.describe_tools()}
"""

        try:
            response = self.llm.chat(prompt, tools=self.tools.list_available_tools())
        except Exception as exc:
            response = {"type": "text", "content": f"Fallback response: {exc}"}

        if response.get("type") != "text":
            response = {"type": "text", "content": response.get("content", "AI error")}

        self.memory.add_assistant(f"{intro}\n\n{response['content']}")
        return f"{intro}\n\n{response['content']}"

    def _maybe_run_tool(self, message: str) -> dict | None:
        normalized = message.lower().strip()

        if "create cube" in normalized or "create a cube" in normalized or normalized == "create cube":
            return self._tool_response("create_cube", {}, "I'll create that in Blender now.", "Done. Cube created.")

        if "create scene" in normalized or "make a scene" in normalized:
            return self._tool_response("create_scene", {"prompt": message}, "I'll create a new scene in Blender now.", "Done. Scene created.")

        if "scene info" in normalized or "tell me the scene" in normalized:
            return self._tool_response("scene_info", {}, "I'll inspect the current scene for you.", "Scene info retrieved.")

        if "add lighting" in normalized:
            return self._tool_response("add_lighting", {}, "I'll add lighting to the scene.", "Done. Lighting added.")

        if "move camera" in normalized:
            return self._tool_response("move_camera", {}, "I'll reposition the camera.", "Done. Camera moved.")
        if "clean scene" in normalized or "cleanup scene" in normalized or "clear scene" in normalized:
            return self._tool_response("cleanup_scene", {}, "I'll clean the Blender scene.", "Done. Scene cleaned.")
        if "save blender" in normalized or "save project" in normalized:
            path = message.split(" to ", 1)[1].strip() if " to " in normalized else "jarvis_project.blend"
            return self._tool_response("save_project", {"path": path}, "I'll save the Blender project.", "Done. Project saved.")
        if "render preview" in normalized or "preview render" in normalized:
            return self._tool_response("render_preview", {}, "I'll render a preview.", "Done. Preview rendered.")

        # Let the full scene generator own richer briefs so the plan, assets,
        # and execution timeline are persisted as one creative project.
        if "spaceship" in normalized and "bridge" in normalized:
            return None

        if any(keyword in normalized for keyword in ["make a", "create", "build", "design", "scene", "room", "apartment", "command center", "cyberpunk", "sci-fi"]):
            plan = self.planner.plan(message, self.memory)
            self.memory.record_scene(plan)
            intro = self._build_intro(plan, message)
            tool_chain = [
                ("create_environment", {"scene_type": plan["scene_type"]}),
                ("create_material", {"name": f"{plan['style']} material", "color": "#112233", "roughness": 0.3, "metallic": True}),
                ("setup_lighting", {"type": "AREA", "color": "#00aaff", "intensity": 3.0}),
                ("setup_camera", {"position": [0, -6, 4], "rotation": [1.0, 0.0, 0.0], "lens": 35}),
            ]
            results = [self.tools.execute(name, kwargs) for name, kwargs in tool_chain]
            content = "\n".join(result.get("content", "") for result in results if result.get("type") == "tool")
            return {"type": "tool", "content": f"{intro}\n\nCreating scene now.\n\n{content or 'Scene workflow prepared.'}"}

        return None

    def _build_intro(self, plan: dict, message: str) -> str:
        stylistic_hint = ""
        if self.memory.styles:
            stylistic_hint = f" Using your previous {self.memory.styles[-1]} style."
        return (
            f"[{self.mode}] Planning {plan['scene_type']} with a {plan['style']} style.{stylistic_hint}\n"
            f"- Objects: {', '.join(plan['objects']) or 'none'}\n"
            f"- Materials: {', '.join(plan['materials']) or 'none'}\n"
            f"- Lighting: {', '.join(plan['lighting']) or 'none'}"
        )

    def _tool_response(self, tool_name: str, kwargs: dict, intro: str, completion: str) -> dict:
        result = self.tools.execute(tool_name, kwargs)
        if result.get("type") == "error":
            return {"type": "error", "content": result["content"]}
        return {"type": "tool", "content": f"{intro}\n\n{completion}\n\n{result['content']}"}

    def get_status(self) -> dict:
        return {
            "status": "ready",
            "conversation_length": len(self.memory.messages),
            "tools": self.tools.list_available_tools(),
            "styles": self.memory.styles,
            "scene_count": len(self.memory.scenes),
            "last_scene_plan": self.memory.preferences.get("last_scene_plan"),
            "last_style": self.memory.preferences.get("last_style"),
            "last_assets": self.memory.preferences.get("last_assets"),
            "last_execution": self.memory.preferences.get("last_execution"),
        }

    def _execute_scene_plan(self, execution: list[dict], generated: dict, intro: str) -> str:
        completed: list[str] = []
        errors: list[str] = []
        for action in execution:
            tool_name = action.get("tool_name")
            kwargs = {key: value for key, value in action.items() if key not in {"action", "tool_name", "description"}}
            result = self.tools.execute(tool_name, kwargs) if tool_name else None
            if result and result.get("type") == "tool":
                completed.append(action.get("description", tool_name or "action"))
            else:
                errors.append(action.get("description", tool_name or "action"))
        content_lines = [intro, "", "Execution plan created."]
        if completed:
            content_lines.append("Completed actions:")
            content_lines.extend(f"- {item}" for item in completed)
        if errors:
            content_lines.append("Errors:")
            content_lines.extend(f"- {item}" for item in errors)
        return "\n".join(content_lines)

    def _is_creative_scene_request(self, message: str) -> bool:
        normalized = message.lower().strip()
        return any(keyword in normalized for keyword in ["create", "build", "make", "design", "scene", "room", "apartment", "castle", "command center", "cyberpunk", "sci-fi", "medieval", "industrial", "minimalist", "darker", "detail", "continue"])

    def _is_continuation_request(self, message: str) -> bool:
        normalized = message.lower().strip()
        return any(keyword in normalized for keyword in ["make it darker", "darker", "add more detail", "detail", "continue", "continue that scene", "continue previous project", "like last time", "change the style", "more realistic"])
