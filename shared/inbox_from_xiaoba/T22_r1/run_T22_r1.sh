#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
ROOT="$(cd -- "$SCRIPT_DIR/../../.." && pwd)"
BLENDER="/home/hatch/workspace/tools/blender-current/blender"
INPUT="$ROOT/models/T21_silver_sedan_front_refined.blend"
PYTHON_SCRIPT="$SCRIPT_DIR/01_refine_sedan_wheels_r1.py"
LOG="$ROOT/logs/T22_silver_sedan_wheels.log"
mkdir -p "$ROOT/logs" "$ROOT/models" "$ROOT/renders"
[[ -x "$BLENDER" ]] || { echo "Blender executable missing: $BLENDER" >&2; exit 127; }
[[ -f "$INPUT" ]] || { echo "T21 model missing: $INPUT" >&2; exit 2; }
[[ -f "$PYTHON_SCRIPT" ]] || { echo "Python script missing: $PYTHON_SCRIPT" >&2; exit 3; }
echo "Repository: $ROOT"
echo "Blender: $BLENDER"
echo "Input: $INPUT"
echo "Script: $PYTHON_SCRIPT"
echo "Log: $LOG"
"$BLENDER" --background "$INPUT" --threads 2 --python-exit-code 1 --python "$PYTHON_SCRIPT" 2>&1 | tee "$LOG"
