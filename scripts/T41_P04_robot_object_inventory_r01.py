# T41 P04 read-only inventory of the standalone robot asset.
# Run with Blender 5.3.1; does not modify or save the Blend.
import bpy
import json
import hashlib
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend")
EXPECTED_SHA256 = "2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076"
REPORT = Path("D:/software/blender/projects/reports/T41_P04_robot_object_inventory_r01.json")

def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def vec(v, digits=5):
    return [round(float(x), digits) for x in v]

if not MODEL.is_file():
    raise FileNotFoundError(str(MODEL))
if Path(bpy.data.filepath).resolve() != MODEL.resolve():
    raise RuntimeError("Unexpected Blend loaded: " + bpy.data.filepath)

model_sha = sha256_file(MODEL)
if model_sha != EXPECTED_SHA256:
    raise RuntimeError("R01 SHA-256 mismatch: " + model_sha)

collection = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if collection is None:
    raise RuntimeError("Missing T41_WHITE_TERMINAL_ASSET collection")

objects = sorted(collection.all_objects, key=lambda o: o.name)
parts = [o for o in objects if o.type in {"MESH", "CURVE", "FONT"}]
type_counts = {kind: sum(1 for o in objects if o.type == kind) for kind in sorted({o.type for o in objects})}
if len(parts) != 149:
    raise RuntimeError("Expected 149 geometry/text parts, found " + str(len(parts)))
if type_counts.get("MESH") != 142 or type_counts.get("FONT") != 6 or type_counts.get("CURVE") != 1:
    raise RuntimeError("Unexpected asset part type counts: " + json.dumps(type_counts))
if type_counts.get("EMPTY", 0) != 1:
    raise RuntimeError("Expected one standalone root Empty, found " + str(type_counts.get("EMPTY", 0)))

records = []
all_world = []
for obj in objects:
    corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    if corners and obj.type in {"MESH", "CURVE", "FONT"}:
        mins = [min(v[i] for v in corners) for i in range(3)]
        maxs = [max(v[i] for v in corners) for i in range(3)]
        all_world.extend(corners)
    elif corners:
        mins = [min(v[i] for v in corners) for i in range(3)]
        maxs = [max(v[i] for v in corners) for i in range(3)]
    else:
        mins = maxs = [0.0, 0.0, 0.0]
    mesh = obj.data if obj.type == "MESH" else None
    records.append({
        "name": obj.name,
        "type": obj.type,
        "parent": obj.parent.name if obj.parent else None,
        "location_local": vec(obj.location),
        "location_world": vec(obj.matrix_world.translation),
        "dimensions_world": vec(obj.dimensions),
        "bbox_min_world": vec(mins),
        "bbox_max_world": vec(maxs),
        "mesh_vertices": len(mesh.vertices) if mesh else None,
        "mesh_polygons": len(mesh.polygons) if mesh else None,
        "materials": sorted({slot.material.name for slot in obj.material_slots if slot.material}),
        "hide_render": bool(obj.hide_render),
    })

if all_world:
    overall_min = [min(v[i] for v in all_world) for i in range(3)]
    overall_max = [max(v[i] for v in all_world) for i in range(3)]
else:
    overall_min = overall_max = [0.0, 0.0, 0.0]

tokens = [
    "screen", "display", "card", "reader", "scan", "qr", "grille", "vent",
    "speaker", "door", "hinge", "handle", "lock", "cable", "grommet",
    "logo", "label", "light", "led", "beacon", "arrow", "reflect",
    "panel", "base", "shell", "camera", "button", "slot", "etc"
]
groups = {}
for token in tokens:
    matches = [r["name"] for r in records if token in r["name"].lower()]
    if matches:
        groups[token] = matches

report = {
    "status": "READ_ONLY_INVENTORY_COMPLETE",
    "model": str(MODEL),
    "model_bytes": MODEL.stat().st_size,
    "model_sha256": model_sha,
    "blender_version": bpy.app.version_string,
    "asset_collection": collection.name,
    "collection_object_count_including_root": len(objects),
    "asset_part_count": len(parts),
    "type_counts": type_counts,
    "mesh_count": type_counts.get("MESH", 0),
    "font_count": type_counts.get("FONT", 0),
    "curve_count": type_counts.get("CURVE", 0),
    "material_count": len({slot.material.name for o in parts for slot in o.material_slots if slot.material}),
    "overall_bbox_min_world": vec(overall_min),
    "overall_bbox_max_world": vec(overall_max),
    "overall_dimensions_world": vec([overall_max[i] - overall_min[i] for i in range(3)]),
    "name_groups": groups,
    "objects": records,
    "blend_saved": False
}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("P04_INVENTORY=" + json.dumps({
    "status": report["status"],
    "model_sha256": model_sha,
    "collection_object_count_including_root": len(objects),
    "asset_part_count": len(parts),
    "type_counts": type_counts,
    "material_count": report["material_count"],
    "overall_dimensions_world": report["overall_dimensions_world"],
    "report": str(REPORT),
}, ensure_ascii=False))
