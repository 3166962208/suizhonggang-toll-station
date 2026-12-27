#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
ROOT="$(cd -- "$SCRIPT_DIR/../../.." && pwd)"
BLENDER="/home/hatch/workspace/tools/blender-current/blender"
INPUT="$ROOT/models/T26_silver_sedan_window_frames.blend"
PYTHON_SCRIPT="$SCRIPT_DIR/01_rebuild_sedan_body_lines_r1.py"
LOG="$ROOT/logs/T27_silver_sedan_body_lines.log"
mkdir -p "$ROOT/logs"
[[ -x "$BLENDER" ]] || { echo "Blender executable missing: $BLENDER" >&2; exit 127; }
[[ -f "$INPUT" ]] || { echo "T26 model missing: $INPUT" >&2; exit 2; }
"$BLENDER" --background "$INPUT" --threads 2 --python-exit-code 1 --python "$PYTHON_SCRIPT" 2>&1 | tee "$LOG"
