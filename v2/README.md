# AI Blender Assistant v2

AI Blender Assistant v2 is a FastAPI-based creative assistant that combines conversational AI, tool-aware orchestration, and Blender automation.

## What is included

- FastAPI chat endpoint at `/chat`
- Health endpoint at `/health`
- Jarvis personality and memory persistence
- Blender command routing for cube creation, scene creation, scene inspection, lighting, and camera control
- A lightweight tool registry for future extension
- A dashboard with conversation history and system state

## Run locally

```bash
cd v2
python3 -m uvicorn dashboard.app:app --reload
```

## Test locally

```bash
cd v2
python3 -m unittest discover -s tests -v
```

## Creative Director Mode

Jarvis can now plan and execute creative production workflows rather than only responding to simple commands.

### Planner workflow

High-level requests such as:

- "Create a futuristic cyberpunk apartment"
- "Make a sci-fi command center"

are turned into structured scene plans with:

- scene type
- style
- objects
- materials
- lighting
- camera intent

### Creative tools

The creative tool layer supports:

- `create_environment`
- `create_material`
- `setup_lighting`
- `setup_camera`
- `create_asset`

### Blender Integration

### Install the add-on

1. Open Blender.
2. Open Edit > Preferences > Add-ons.
3. Choose Install from Disk.
4. Select [v2/blender/addon.py](v2/blender/addon.py).
5. Enable the add-on.

### Start the bridge

Run the bridge from the v2 project directory:

```bash
python3 - <<'PY'
from blender.bridge import BlenderSocketBridge
bridge = BlenderSocketBridge()
bridge.start()
print('bridge ready')
PY
```

### Available commands

The bridge and add-on support:

- `create_cube`
- `create_scene`
- `scene_info`
- `add_lighting`
- `move_camera`

### Troubleshooting

- If the bridge cannot connect, confirm that the add-on is enabled and the socket listener is running on port 5000.
- If Blender is not installed, the local unit tests still work because the Blender path is mocked.

## Notes

- The system gracefully falls back to a local response when no AI provider API key is configured.
- Blender commands are validated and routed over a socket bridge; a running add-on or bridge implementation can consume them.
