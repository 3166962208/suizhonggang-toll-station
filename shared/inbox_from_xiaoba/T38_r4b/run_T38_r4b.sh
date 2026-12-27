#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BLENDER="${BLENDER_BIN:-/home/hatch/workspace/tools/blender-current/blender}"
SCRIPT="$ROOT/shared/inbox_from_xiaoba/T38_r4b/01_expand_canopy_supports_r4b.py"
INPUT="$ROOT/models/T38_r3_toll_islands_expanded.blend"
OUTPUT="$ROOT/models/T38_r4b_canopy_supports_expanded.blend"
REPORT="$ROOT/logs/T38_r4b_supports_report.json"
PREVIEW="$ROOT/renders/T38_r4b_supports_preview.png"
LOG="$ROOT/logs/T38_r4b_supports.log"
mkdir -p "$ROOT/logs" "$ROOT/renders" "$ROOT/models"
test -x "$BLENDER"
test -f "$SCRIPT"
test -f "$INPUT"
set +e
"$BLENDER" -b "$INPUT" --python "$SCRIPT" 2>&1 | tee "$LOG"
BLENDER_STATUS=${PIPESTATUS[0]}
set -e
if [ ! -s "$REPORT" ]; then echo "ERROR: support report missing; inspect $LOG"; exit 1; fi
if [ ! -s "$OUTPUT" ]; then echo "ERROR: expanded support model missing; inspect $REPORT"; exit 1; fi
if [ "$BLENDER_STATUS" -ne 0 ]; then echo "ERROR: Blender exited $BLENDER_STATUS; inspect report"; exit "$BLENDER_STATUS"; fi
if [ ! -s "$PREVIEW" ]; then echo "ERROR: Cycles CPU preview missing; inspect report"; exit 1; fi
echo "T38_r4b canopy support expansion completed."
