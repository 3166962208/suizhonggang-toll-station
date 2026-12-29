# Read-only inspection of an existing R02 file; never saves or modifies the Blend.
import bpy
import json
import hashlib
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02.blend")
REPORT = Path("D:/software/blender/projects/reports/T41_R02_existing_file_audit.json")
TARGET = "T41_R5_marking_red_reflector"

def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def vec(v):
    return [round(float(x), 6) for x in v]

def bounds(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mins = [min(p[i] for p in pts) for i in range(3)]
    maxs = [max(p[i] for p in pts) for i in range(3)]
    return mins, maxs

if not MODEL.is_file():
    raise FileNotFoundError(str(MODEL))
if Path(bpy.data.filepath).resolve() != MODEL.resolve():
    raise RuntimeError("Unexpected Blend loaded: " + bpy.data.filepath)

collection = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if collection is None:
    raise RuntimeError("Standalone asset collection missing")
objects = sorted(collection.all_objects, key=lambda o: o.name)
parts = [o for o in objects if o.type in {"MESH", "CURVE", "FONT"}]
type_counts = {kind: sum(1 for o in objects if o.type == kind) for kind in sorted({o.type for o in objects})}
target = bpy.data.objects.get(TARGET)
if target is None:
    raise RuntimeError("Target reflector missing")
mins, maxs = bounds(target)
materials = sorted({slot.material.name for slot in target.material_slots if slot.material})

report = {
    "status": "READ_ONLY_EXISTING_R02_AUDIT_COMPLETE",
    "model": str(MODEL),
    "model_bytes": MODEL.stat().st_size,
    "model_sha256": sha256_file(MODEL),
    "blender_version": bpy.app.version_string,
    "collection_objects_including_root": len(objects),
    "asset_parts": len(parts),
    "type_counts": type_counts,
    "materials": len({slot.material.name for o in parts for slot in o.material_slots if slot.material}),
    "target": {
        "name": target.name,
        "type": target.type,
        "vertices": len(target.data.vertices) if target.type == "MESH" else None,
        "dimensions_world": vec(target.dimensions),
        "world_min": vec(mins),
        "world_max": vec(maxs),
        "center_z": round((mins[2] + maxs[2]) / 2, 6),
        "material_names": materials
    },
    "blend_saved": False
}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("R02_EXISTING_AUDIT=" + json.dumps({
    "status": report["status"],
    "model_sha256": report["model_sha256"],
    "model_bytes": report["model_bytes"],
    "collection_objects_including_root": report["collection_objects_including_root"],
    "asset_parts": report["asset_parts"],
    "type_counts": type_counts,
    "material_count": report["materials"],
    "target_dimensions_world": report["target"]["dimensions_world"],
    "target_world_min": report["target"]["world_min"],
    "target_world_max": report["target"]["world_max"],
    "target_center_z": report["target"]["center_z"],
    "report": str(REPORT)
}, ensure_ascii=False))
