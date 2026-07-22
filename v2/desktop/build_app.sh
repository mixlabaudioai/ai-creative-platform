#!/bin/bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"
python3 -m pip install pyinstaller >/dev/null
python3 -m PyInstaller --clean desktop/pyinstaller.spec
