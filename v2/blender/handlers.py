from __future__ import annotations

from typing import Any


def handle_command(command: dict[str, Any]) -> dict[str, Any]:
    """Handle a Blender command payload and return a success/error response."""
    action = str(command.get("action", "")).strip().lower()
    parameters = command.get("parameters", {}) or {}

    try:
        if action == "create_object":
            try:
                import bpy
            except ImportError:
                object_type = str(parameters.get("type", "cube")).lower()
                return {"status": "success", "result": f"Created {object_type} (simulated)"}

            object_type = str(parameters.get("type", "cube")).lower()
            if object_type not in {"cube", "sphere", "cylinder", "plane"}:
                object_type = "cube"
            bpy.ops.mesh.primitive_cube_add(size=2) if object_type == "cube" else None
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1) if object_type == "sphere" else None
            bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=2) if object_type == "cylinder" else None
            bpy.ops.mesh.primitive_plane_add(size=2) if object_type == "plane" else None
            obj = bpy.context.object
            if obj:
                obj.name = str(parameters.get("name", obj.name))
                obj.location = tuple(parameters.get("location", [0, 0, 0]))
                obj.dimensions = tuple(parameters.get("dimensions", obj.dimensions))
            return {"status": "success", "result": f"Created {object_type}"}

        if action == "cleanup_scene":
            try:
                import bpy
            except ImportError:
                return {"status": "success", "result": "Scene cleaned (simulated)"}
            bpy.ops.object.select_all(action="SELECT")
            bpy.ops.object.delete(use_global=False)
            return {"status": "success", "result": "Scene cleaned"}

        if action == "save_project":
            path = str(parameters.get("path", ""))
            if not path:
                return {"status": "error", "result": "A project path is required"}
            try:
                import bpy
            except ImportError:
                return {"status": "success", "result": f"Project saved to {path} (simulated)"}
            bpy.ops.wm.save_as_mainfile(filepath=path)
            return {"status": "success", "result": f"Project saved to {path}"}

        if action == "render_preview":
            path = str(parameters.get("path", ""))
            try:
                import bpy
            except ImportError:
                return {"status": "success", "result": "Preview rendered (simulated)"}
            if path:
                bpy.context.scene.render.filepath = path
            bpy.ops.render.render(write_still=bool(path))
            return {"status": "success", "result": "Preview rendered"}

        if action == "apply_material":
            try:
                import bpy
            except ImportError:
                material_name = str(parameters.get("name", "material"))
                return {"status": "success", "result": f"Applied material {material_name} (simulated)"}

            material_name = str(parameters.get("name", "material"))
            color = parameters.get("color", "#ffffff")
            material = bpy.data.materials.new(name=material_name)
            material.diffuse_color = tuple(int(color.lstrip('#')[i:i+2], 16) / 255.0 for i in (0, 2, 4))
            if bpy.context.selected_objects:
                for obj in bpy.context.selected_objects:
                    obj.data.materials.clear()
                    obj.data.materials.append(material)
            return {"status": "success", "result": f"Applied material {material_name}"}

        if action == "create_light":
            try:
                import bpy
            except ImportError:
                light_type = str(parameters.get("type", "AREA")).upper()
                return {"status": "success", "result": f"Created {light_type} light (simulated)"}

            light_type = str(parameters.get("type", "AREA")).upper()
            bpy.ops.object.light_add(type=light_type, location=(0, 0, 5))
            return {"status": "success", "result": f"Created {light_type} light"}

        if action == "setup_camera":
            try:
                import bpy
            except ImportError:
                return {"status": "success", "result": "Configured camera (simulated)"}

            bpy.ops.object.camera_add(location=(0, -6, 4), rotation=(1.0, 0.0, 0.0))
            return {"status": "success", "result": "Configured camera"}

    except Exception as exc:  # pragma: no cover - used when Blender is unavailable
        return {"status": "error", "result": str(exc)}

    return {"status": "error", "result": f"Unsupported command: {action}"}
