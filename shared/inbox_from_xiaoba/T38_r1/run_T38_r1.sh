#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BLENDER="${BLENDER_BIN:-/home/hatch/workspace/tools/blender-current/blender}"
SCRIPT="$ROOT/shared/inbox_from_xiaoba/T38_r1/01_audit_multilane_layout_r1.py"
INPUT="$ROOT/models/T37_pavement_markings_corrected.blend"
LOG="$ROOT/logs/T38_r1_lane_layout_audit.log"
AUDIT="$ROOT/logs/T38_r1_lane_layout_audit.json"
PREVIEW="$ROOT/renders/T38_r1_lane_layout_preview.png"
mkdir -p "$ROOT/logs" "$ROOT/renders"
test -x "$BLENDER"
test -f "$SCRIPT"
test -f "$INPUT"
set +e
"$BLENDER" -b "$INPUT" --python "$SCRIPT" 2>&1 | tee "$LOG"
BLENDER_STATUS=${PIPESTATUS[0]}
set -e
if [ ! -s "$AUDIT" ]; then
  echo "ERROR: audit JSON was not written; inspect $LOG"
  exit 1
fi
if [ "$BLENDER_STATUS" -ne 0 ]; then
  echo "ERROR: Blender exited $BLENDER_STATUS; geometry audit JSON was retained at $AUDIT"
  exit "$BLENDER_STATUS"
fi
if [ ! -s "$PREVIEW" ]; then
  echo "ERROR: Cycles CPU render returned success but preview is missing"
  exit 1
fi
echo "T38_r1 audit and Cycles CPU preview completed."
