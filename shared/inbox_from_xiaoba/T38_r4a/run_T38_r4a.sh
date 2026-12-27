#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BLENDER="${BLENDER_BIN:-/home/hatch/workspace/tools/blender-current/blender}"
SCRIPT="$ROOT/shared/inbox_from_xiaoba/T38_r4a/01_audit_canopy_expansion_r4a.py"
INPUT="$ROOT/models/T38_r3_toll_islands_expanded.blend"
REPORT="$ROOT/logs/T38_r4a_canopy_audit.json"
PREVIEW="$ROOT/renders/T38_r4a_canopy_audit_preview.png"
LOG="$ROOT/logs/T38_r4a_canopy_audit.log"
mkdir -p "$ROOT/logs" "$ROOT/renders"
test -x "$BLENDER"
test -f "$SCRIPT"
test -f "$INPUT"
set +e
"$BLENDER" -b "$INPUT" --python "$SCRIPT" 2>&1 | tee "$LOG"
BLENDER_STATUS=${PIPESTATUS[0]}
set -e
if [ ! -s "$REPORT" ]; then echo "ERROR: canopy audit report missing"; exit 1; fi
if [ "$BLENDER_STATUS" -ne 0 ]; then echo "ERROR: Blender exited $BLENDER_STATUS"; exit "$BLENDER_STATUS"; fi
if [ ! -s "$PREVIEW" ]; then echo "ERROR: Cycles CPU preview missing"; exit 1; fi
echo "T38_r4a canopy audit completed."
