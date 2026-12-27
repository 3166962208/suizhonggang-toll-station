#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
ROOT="$(cd -- "$SCRIPT_DIR/../../.." && pwd)"

BLENDER="/home/hatch/workspace/tools/blender-current/blender"
INPUT="$ROOT/models/T02_lane_foundation.blend"
PYTHON_SCRIPT="$SCRIPT_DIR/01_add_lane_equipment_r1.py"
LOG="$ROOT/logs/T03_lane_equipment.log"

mkdir -p "$ROOT/logs" "$ROOT/models" "$ROOT/renders"

if [[ ! -x "$BLENDER" ]]; then
  echo "ERROR: Blender executable not found or not executable: $BLENDER" >&2
  exit 127
fi
if [[ ! -f "$INPUT" ]]; then
  echo "ERROR: T02 foundation model not found: $INPUT" >&2
  exit 2
fi
if [[ ! -f "$PYTHON_SCRIPT" ]]; then
  echo "ERROR: T03 Python script not found: $PYTHON_SCRIPT" >&2
  exit 3
fi

echo "Repository: $ROOT"
echo "Blender: $BLENDER"
echo "Input: $INPUT"
echo "Script: $PYTHON_SCRIPT"
echo "Log: $LOG"

set -o pipefail
"$BLENDER" \
  --background "$INPUT" \
  --threads 2 \
  --python-exit-code 1 \
  --python "$PYTHON_SCRIPT" \
  2>&1 | tee "$LOG"
