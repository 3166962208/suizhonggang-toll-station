# T41 R02: resize only the photo-confirmed marking-side red reflector.
# This creates a new Blend from R01; it does not overwrite R01 and does not render.
import bpy
import json
import hashlib
from pathlib import Path
from mathutils import Vector

INPUT = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend")
OUTPUT = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend")
REPORT = Path("D:/software/blender/projects/reports/T41_R02_reflector_fix_geometry_report.json")
EXPECTED_INPUT_SHA256 = "2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076"
TARGET_OBJECT = "T41_R5_marking_red_reflector"
TARGET_LENGTH_M = 0.55
TARGET_CENTER_Z_M = 0.70

def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def world_bounds(obj):
    points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    mins = [min(p[i] for p in points) for i in range(3)]
    maxs = [max(p[i] for p in points) for i in range(3)]
    return mins, maxs

def signature(obj):
    matrix = tuple(round(float(v), 7) for row in obj.matrix_world for v in row)
    dims = tuple(round(float(v), 7) for v in obj.dimensions)
    data_name = obj.data.name if obj.data else None
    material_names = tuple(sorted(slot.material.name for slot in obj.material_slots if slot.material))
    return (obj.type, matrix, dims, data_name, material_names)

if not INPUT.is_file():
    raise FileNotFoundError(str(INPUT))
if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Unexpected input Blend: " + bpy.data.filepath)
if OUTPUT.exists():
    raise FileExistsError("Refusing to overwrite existing R02: " + str(OUTPUT))
input_sha = sha256_file(INPUT)
if input_sha != EXPECTED_INPUT_SHA256:
    raise RuntimeError("R01 SHA-256 mismatch: " + input_sha)

collection = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if collection is None:
    raise RuntimeError("Standalone asset collection missing")
all_objects = sorted(collection.all_objects, key=lambda o: o.name)
asset_parts = [o for o in all_objects if o.type in {"MESH", "CURVE", "FONT"}]
if len(asset_parts) != 149:
    raise RuntimeError("Expected 149 robot parts, got " + str(len(asset_parts)))

target = bpy.data.objects.get(TARGET_OBJECT)
if target is None or target.name not in {o.name for o in asset_parts}:
    raise RuntimeError("Target object missing from robot asset: " + TARGET_OBJECT)
if target.type != "MESH":
    raise RuntimeError("Target must be a mesh, got " + target.type)
if target.data.users != 1:
    raise RuntimeError("Target mesh datablock is shared; refusing to modify")

before_min, before_max = world_bounds(target)
before_length = before_max[2] - before_min[2]
before_center = (before_max[2] + before_min[2]) / 2.0
if abs(before_length - 0.273) > 0.002:
    raise RuntimeError("Unexpected source reflector length: " + str(before_length))

# Snapshot all other asset objects; only the reflector mesh may change.
other_signatures_before = {
    obj.name: signature(obj) for obj in asset_parts if obj.name != TARGET_OBJECT
}

matrix_world = target.matrix_world.copy()
matrix_inverse = matrix_world.inverted()
factor = TARGET_LENGTH_M / before_length

for vertex in target.data.vertices:
    world_co = matrix_world @ vertex.co
    world_co.z = TARGET_CENTER_Z_M + (world_co.z - before_center) * factor
    vertex.co = matrix_inverse @ world_co

target.data.update()
bpy.context.view_layer.update()

after_min, after_max = world_bounds(target)
after_length = after_max[2] - after_min[2]
after_center = (after_max[2] + after_min[2]) / 2.0
if abs(after_length - TARGET_LENGTH_M) > 0.002:
    raise RuntimeError("Target length verification failed: " + str(after_length))
if abs(after_center - TARGET_CENTER_Z_M) > 0.002:
    raise RuntimeError("Target center verification failed: " + str(after_center))

other_signatures_after = {
    obj.name: signature(obj) for obj in asset_parts if obj.name != TARGET_OBJECT
}
if other_signatures_before != other_signatures_after:
    raise RuntimeError("A non-target asset object changed unexpectedly")

REPORT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
output_sha = sha256_file(OUTPUT)

report = {
    "status": "R02_REFLECTOR_GEOMETRY_SAVED",
    "blender_version": bpy.app.version_string,
    "input_model": str(INPUT),
    "input_bytes": INPUT.stat().st_size,
    "input_sha256": input_sha,
    "output_model": str(OUTPUT),
    "output_bytes": OUTPUT.stat().st_size,
    "output_sha256": output_sha,
    "target_object": TARGET_OBJECT,
    "target_mesh_vertices": len(target.data.vertices),
    "target_length_before_m": round(before_length, 6),
    "target_center_z_before_m": round(before_center, 6),
    "target_world_bounds_before_m": {
        "min": [round(float(v), 6) for v in before_min],
        "max": [round(float(v), 6) for v in before_max]
    },
    "target_length_after_m": round(after_length, 6),
    "target_center_z_after_m": round(after_center, 6),
    "target_world_bounds_after_m": {
        "min": [round(float(v), 6) for v in after_min],
        "max": [round(float(v), 6) for v in after_max]
    },
    "target_length_factor": round(factor, 6),
    "asset_parts": len(asset_parts),
    "non_target_objects_unchanged": True,
    "rendered": False,
    "physical_1_to_1_verified": False,
    "user_acceptance": False
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("R02_RESULT=" + json.dumps({
    "status": report["status"],
    "output_model": str(OUTPUT),
    "output_bytes": report["output_bytes"],
    "output_sha256": output_sha,
    "target_length_after_m": report["target_length_after_m"],
    "target_center_z_after_m": report["target_center_z_after_m"],
    "non_target_objects_unchanged": True,
    "report": str(REPORT)
}, ensure_ascii=False))
