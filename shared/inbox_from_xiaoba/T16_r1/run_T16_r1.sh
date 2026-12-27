#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
ROOT="$(cd -- "$SCRIPT_DIR/../../.." && pwd)"

BLENDER="/home/hatch/workspace/tools/blender-current/blender"
INPUT="$ROOT/models/T15_booth_operator_console_review.blend"
PYTHON_SCRIPT="$SCRIPT_DIR/01_restore_window_visibility_r1.py"
LOG="$ROOT/logs/T16_booth_operator_console.log"

mkdir -p "$ROOT/logs" "$ROOT/models" "$ROOT/renders"

[[ -x "$BLENDER" ]] || {
    echo "Blender executable missing: $BLENDER" >&2
    exit 127
}
[[ -f "$INPUT" ]] || {
    echo "T15 model missing: $INPUT" >&2
    exit 2
}
[[ -f "$PYTHON_SCRIPT" ]] || {
    echo "Python script missing: $PYTHON_SCRIPT" >&2
    exit 3
}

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
