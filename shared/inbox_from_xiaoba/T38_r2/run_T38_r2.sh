#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BLENDER="${BLENDER_BIN:-/home/hatch/workspace/tools/blender-current/blender}"
SCRIPT="$ROOT/shared/inbox_from_xiaoba/T38_r2/01_expand_road_shoulders_r2.py"
INPUT="$ROOT/models/T37_pavement_markings_corrected.blend"
OUTPUT="$ROOT/models/T38_r2_road_base_expanded.blend"
REPORT="$ROOT/logs/T38_r2_road_base_report.json"
PREVIEW="$ROOT/renders/T38_r2_road_base_preview.png"
LOG="$ROOT/logs/T38_r2_road_base.log"
mkdir -p "$ROOT/logs" "$ROOT/renders" "$ROOT/models"
test -x "$BLENDER"
test -f "$SCRIPT"
test -f "$INPUT"
set +e
"$BLENDER" -b "$INPUT" --python "$SCRIPT" 2>&1 | tee "$LOG"
BLENDER_STATUS=${PIPESTATUS[0]}
set -e
if [ ! -s "$REPORT" ]; then
  echo "ERROR: geometry report missing; inspect $LOG"
  exit 1
fi
if [ ! -s "$OUTPUT" ]; then
  echo "ERROR: expanded model was not saved; inspect $REPORT and $LOG"
  exit 1
fi
if [ "$BLENDER_STATUS" -ne 0 ]; then
  echo "ERROR: Blender exited $BLENDER_STATUS; model may be saved, inspect report"
  exit "$BLENDER_STATUS"
fi
if [ ! -s "$PREVIEW" ]; then
  echo "ERROR: model saved but Cycles CPU preview is missing; inspect report"
  exit 1
fi
echo "T38_r2 road and shoulders expansion completed."
