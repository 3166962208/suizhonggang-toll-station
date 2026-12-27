#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BLENDER="${BLENDER_BIN:-/home/hatch/workspace/tools/blender-current/blender}"
SCRIPT="$ROOT/shared/inbox_from_xiaoba/T38_r1/01_audit_multilane_layout_r1.py"
INPUT="$ROOT/models/T37_pavement_markings_corrected.blend"
LOG="$ROOT/logs/T38_r1_lane_layout_audit.log"
mkdir -p "$ROOT/logs" "$ROOT/renders"
test -x "$BLENDER"
test -f "$SCRIPT"
test -f "$INPUT"
"$BLENDER" -b "$INPUT" --python "$SCRIPT" 2>&1 | tee "$LOG"
test -s "$ROOT/logs/T38_r1_lane_layout_audit.json"
test -s "$ROOT/renders/T38_r1_lane_layout_preview.png"
