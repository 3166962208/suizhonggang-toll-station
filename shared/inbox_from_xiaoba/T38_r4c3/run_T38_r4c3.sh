#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BLENDER="${BLENDER_BIN:-/home/hatch/workspace/tools/blender-current/blender}"
SCRIPT="$ROOT/shared/inbox_from_xiaoba/T38_r4c3/01_expand_canopy_roof_r4c3.py"
INPUT="$ROOT/models/T38_r4c2_canopy_truss_expanded.blend"
REPORT="$ROOT/logs/T38_r4c3_roof_report.json"
PREVIEW="$ROOT/renders/T38_r4c3_roof_preview.png"
LOG="$ROOT/logs/T38_r4c3_roof.log"
mkdir -p "$ROOT/logs" "$ROOT/renders"
test -x "$BLENDER"
test -f "$SCRIPT"
test -f "$INPUT"
set +e
"$BLENDER" -b "$INPUT" --python "$SCRIPT" 2>&1 | tee "$LOG"
STATUS=${PIPESTATUS[0]}
set -e
if [ ! -s "$REPORT" ]; then echo "ERROR: roof report missing; inspect $LOG"; exit 1; fi
if [ "$STATUS" -ne 0 ]; then echo "ERROR: Blender exited $STATUS; inspect report"; exit "$STATUS"; fi
if [ ! -s "$PREVIEW" ]; then echo "ERROR: Cycles CPU preview missing; inspect report"; exit 1; fi
echo "T38_r4c3 canopy roof expansion completed."
