# AI Blender Assistant

A desktop AI assistant with persistent, local conversation memory and a
CustomTkinter interface. The AI boundary is deliberately separate from the UI,
so Blender, voice, tools, uploads, and additional providers can be added without
rewriting the conversation workflow.

## Run

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.
4. From the repository root, run `python -m v1.main`.

The first launch creates `conversations/latest.json`. Conversation history is
saved after every message and retains the most recent `MAX_HISTORY` messages.

## Configuration

`MODEL_NAME`, `MAX_HISTORY`, `TEMPERATURE`, `GEMINI_API_KEY`, and optionally
`CONVERSATION_DIR` are read from `.env` at startup. Invalid numeric values fall
back to safe defaults.

## Development checks

Run `python -m compileall -q v1` for syntax validation. The core services accept
dependencies through constructors, which makes provider and memory behavior
straightforward to test without a GUI or network connection.
