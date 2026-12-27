#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BLENDER="${BLENDER_BIN:-/home/hatch/workspace/tools/blender-current/blender}"
SCRIPT="$ROOT/shared/inbox_from_xiaoba/T38_r4c2/01_expand_canopy_truss_r4c2.py"
INPUT="$ROOT/models/T38_r4b_canopy_supports_expanded.blend"
OUTPUT="$ROOT/models/T38_r4c2_canopy_truss_expanded.blend"
REPORT="$ROOT/logs/T38_r4c2_truss_report.json"
PREVIEW="$ROOT/renders/T38_r4c2_truss_preview.png"
LOG="$ROOT/logs/T38_r4c2_truss.log"
mkdir -p "$ROOT/logs" "$ROOT/renders" "$ROOT/models"
test -x "$BLENDER"
test -f "$SCRIPT"
test -f "$INPUT"
set +e
"$BLENDER" -b "$INPUT" --python "$SCRIPT" 2>&1 | tee "$LOG"
BLENDER_STATUS=${PIPESTATUS[0]}
set -e
if [ "$BLENDER_STATUS" -ne 0 ]; then echo "ERROR: Blender exited $BLENDER_STATUS; inspect $REPORT and $LOG"; exit "$BLENDER_STATUS"; fi
test -s "$OUTPUT"
test -s "$REPORT"
test -s "$PREVIEW"
echo "T38_r4c2 canopy truss expansion completed."
