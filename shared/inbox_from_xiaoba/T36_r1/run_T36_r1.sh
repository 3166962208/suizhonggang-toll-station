#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
ROOT="$(cd -- "$SCRIPT_DIR/../../.." && pwd)"
BLENDER="/home/hatch/workspace/tools/blender-current/blender"
INPUT="$ROOT/models/T35_ats_refined.blend"
PY="$SCRIPT_DIR/01_refine_lane_signal_r1.py"
LOG="$ROOT/logs/T36_lane_signal.log"
mkdir -p "$ROOT/logs" "$ROOT/renders" "$ROOT/models"
[[ -x "$BLENDER" ]] || { echo "Blender missing: $BLENDER" >&2; exit 127; }
[[ -f "$INPUT" ]] || { echo "Input model missing: $INPUT" >&2; exit 2; }
[[ -f "$PY" ]] || { echo "Python script missing: $PY" >&2; exit 3; }
"$BLENDER" --background "$INPUT" --threads 2 --python-exit-code 1 --python "$PY" 2>&1 | tee "$LOG"
