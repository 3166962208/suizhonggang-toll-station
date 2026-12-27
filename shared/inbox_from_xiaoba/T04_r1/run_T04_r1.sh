#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
ROOT="$(cd -- "$SCRIPT_DIR/../../.." && pwd)"
BLENDER="/home/hatch/workspace/tools/blender-current/blender"

INPUT="$ROOT/models/T03_lane_equipment.blend"
PYTHON_SCRIPT="$SCRIPT_DIR/01_add_stop_line_r1.py"
LOG="$ROOT/logs/T04_stop_line.log"

mkdir -p "$ROOT/logs" "$ROOT/models" "$ROOT/renders"

[[ -x "$BLENDER" ]] || { echo "Blender not executable: $BLENDER" >&2; exit 127; }
[[ -f "$INPUT" ]] || { echo "T03 model missing: $INPUT" >&2; exit 2; }
[[ -f "$PYTHON_SCRIPT" ]] || { echo "T04 script missing: $PYTHON_SCRIPT" >&2; exit 3; }

echo "Repository: $ROOT"
echo "Blender: $BLENDER"
echo "Input: $INPUT"
echo "Script: $PYTHON_SCRIPT"
echo "Log: $LOG"

"$BLENDER" \
  --background "$INPUT" \
  --threads 2 \
  --python-exit-code 1 \
  --python "$PYTHON_SCRIPT" \
  2>&1 | tee "$LOG"
