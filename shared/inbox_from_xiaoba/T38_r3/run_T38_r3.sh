#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BLENDER="${BLENDER_BIN:-/home/hatch/workspace/tools/blender-current/blender}"
SCRIPT="$ROOT/shared/inbox_from_xiaoba/T38_r3/01_expand_toll_islands_r3.py"
INPUT="$ROOT/models/T38_r2_road_base_expanded.blend"
OUTPUT="$ROOT/models/T38_r3_toll_islands_expanded.blend"
REPORT="$ROOT/logs/T38_r3_toll_islands_report.json"
PREVIEW="$ROOT/renders/T38_r3_toll_islands_preview.png"
LOG="$ROOT/logs/T38_r3_toll_islands.log"
mkdir -p "$ROOT/logs" "$ROOT/renders" "$ROOT/models"
test -x "$BLENDER"
test -f "$SCRIPT"
test -f "$INPUT"
set +e
"$BLENDER" -b "$INPUT" --python "$SCRIPT" 2>&1 | tee "$LOG"
BLENDER_STATUS=${PIPESTATUS[0]}
set -e
if [ ! -s "$REPORT" ]; then
  echo "ERROR: island audit report missing; inspect $LOG"
  exit 1
fi
if [ ! -s "$OUTPUT" ]; then
  echo "ERROR: expanded island model was not saved; inspect $REPORT and $LOG"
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
echo "T38_r3 toll island expansion completed."
