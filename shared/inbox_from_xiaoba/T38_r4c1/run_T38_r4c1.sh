#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BLENDER="${BLENDER_BIN:-/home/hatch/workspace/tools/blender-current/blender}"
SCRIPT="$ROOT/shared/inbox_from_xiaoba/T38_r4c1/01_audit_truss_roof_topology_r4c1.py"
INPUT="$ROOT/models/T38_r4b_canopy_supports_expanded.blend"
REPORT="$ROOT/logs/T38_r4c1_structure_audit.json"
PREVIEW="$ROOT/renders/T38_r4c1_structure_audit_preview.png"
LOG="$ROOT/logs/T38_r4c1_structure_audit.log"
mkdir -p "$ROOT/logs" "$ROOT/renders"
test -x "$BLENDER"
test -f "$SCRIPT"
test -f "$INPUT"
set +e
"$BLENDER" -b "$INPUT" --python "$SCRIPT" 2>&1 | tee "$LOG"
BLENDER_STATUS=${PIPESTATUS[0]}
set -e
if [ ! -s "$REPORT" ]; then echo "ERROR: topology audit report missing; inspect $LOG"; exit 1; fi
if [ "$BLENDER_STATUS" -ne 0 ]; then echo "ERROR: Blender exited $BLENDER_STATUS; inspect report"; exit "$BLENDER_STATUS"; fi
if [ ! -s "$PREVIEW" ]; then echo "ERROR: Cycles CPU preview missing; inspect report"; exit 1; fi
echo "T38_r4c1 truss/roof topology audit completed."
