"""Safe Blender Python script builders.

Scripts are data only; execution is delegated to a configured Blender bridge.
"""

from __future__ import annotations

import json


def create_scene_script(prompt: str) -> str:
    """Build a minimal, inspectable Blender script for a requested scene."""
    safe_prompt = json.dumps(prompt)
    return f'''import bpy

# Request: {safe_prompt}
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0))
scene = bpy.context.scene
scene["ai_blender_prompt"] = {safe_prompt}
'''
