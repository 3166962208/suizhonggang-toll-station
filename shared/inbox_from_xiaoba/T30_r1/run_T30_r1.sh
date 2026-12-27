#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
ROOT="$(cd -- "$SCRIPT_DIR/../../.." && pwd)"
BLENDER="/home/hatch/workspace/tools/blender-current/blender"
INPUT="$ROOT/models/T29_silver_sedan_materials_refined.blend"
PYTHON_SCRIPT="$SCRIPT_DIR/01_audit_station_assets_r1.py"
LOG="$ROOT/logs/T30_station_asset_audit.log"

mkdir -p "$ROOT/logs" "$ROOT/renders"
[[ -x "$BLENDER" ]] || { echo "Blender executable missing: $BLENDER" >&2; exit 127; }
[[ -f "$INPUT" ]] || { echo "Input model missing: $INPUT" >&2; exit 2; }
[[ -f "$PYTHON_SCRIPT" ]] || { echo "Python script missing: $PYTHON_SCRIPT" >&2; exit 3; }

"$BLENDER" --background "$INPUT" --threads 2 --python-exit-code 1 --python "$PYTHON_SCRIPT" 2>&1 | tee "$LOG"
