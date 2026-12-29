# Independent read-only verification of the R02 reflector-fix Blend.
# Compares every non-target asset object against the R01 inventory report.
import bpy
import json
import hashlib
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend")
R01 = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend")
INVENTORY = Path("D:/software/blender/projects/reports/T41_P04_robot_object_inventory_r01.json")
REPORT = Path("D:/software/blender/projects/reports/T41_R02_reflector_fix_verification.json")
EXPECTED_R01_SHA256 = "2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076"
EXPECTED_R02_SHA256 = "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c"
TARGET = "T41_R5_marking_red_reflector"
TARGET_LENGTH_M = 0.55
TARGET_CENTER_Z_M = 0.70

def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def vec(v):
    return [round(float(x), 5) for x in v]

def current_record(obj):
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mins = [min(p[i] for p in corners) for i in range(3)]
    maxs = [max(p[i] for p in corners) for i in range(3)]
    mesh = obj.data if obj.type == "MESH" else None
    return {
        "name": obj.name,
        "type": obj.type,
        "parent": obj.parent.name if obj.parent else None,
        "location_world": vec(obj.matrix_world.translation),
        "dimensions_world": vec(obj.dimensions),
        "bbox_min_world": vec(mins),
        "bbox_max_world": vec(maxs),
        "mesh_vertices": len(mesh.vertices) if mesh else None,
        "mesh_polygons": len(mesh.polygons) if mesh else None,
        "materials": sorted({slot.material.name for slot in obj.material_slots if slot.material}),
        "hide_render": bool(obj.hide_render),
    }

if not MODEL.is_file() or not R01.is_file() or not INVENTORY.is_file():
    raise FileNotFoundError("R02, R01, or R01 inventory file is missing")
if Path(bpy.data.filepath).resolve() != MODEL.resolve():
    raise RuntimeError("Unexpected Blend loaded: " + bpy.data.filepath)

r01_sha = sha256_file(R01)
r02_sha = sha256_file(MODEL)
if r01_sha != EXPECTED_R01_SHA256:
    raise RuntimeError("R01 changed: " + r01_sha)
if r02_sha != EXPECTED_R02_SHA256:
    raise RuntimeError("R02 SHA-256 mismatch: " + r02_sha)

baseline = json.loads(INVENTORY.read_text(encoding="utf-8"))
expected_records = {r["name"]: r for r in baseline["objects"]}
collection = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if collection is None:
    raise RuntimeError("Standalone asset collection missing")
objects = sorted(collection.all_objects, key=lambda o: o.name)
parts = [o for o in objects if o.type in {"MESH", "CURVE", "FONT"}]
if len(objects) != 150 or len(parts) != 149:
    raise RuntimeError("Unexpected R02 asset object counts: " + str((len(objects), len(parts))))

current_names = {o.name for o in objects}
if current_names != set(expected_records):
    missing = sorted(set(expected_records) - current_names)
    extra = sorted(current_names - set(expected_records))
    raise RuntimeError("R02 object-name set differs from R01 inventory; missing=" + repr(missing) + " extra=" + repr(extra))

mismatches = []
target_record = None
for obj in objects:
    current = current_record(obj)
    expected = expected_records[obj.name]
    if obj.name == TARGET:
        target_record = current
        # All non-Z properties of the target must remain consistent.
        checks = ["type", "parent", "location_world", "mesh_vertices", "mesh_polygons", "materials", "hide_render"]
        for key in checks:
            if current[key] != expected[key]:
                mismatches.append({"object": obj.name, "field": key, "expected": expected[key], "actual": current[key]})
        for axis in (0, 1):
            if current["dimensions_world"][axis] != expected["dimensions_world"][axis]:
                mismatches.append({"object": obj.name, "field": "dimensions_world[" + str(axis) + "]", "expected": expected["dimensions_world"][axis], "actual": current["dimensions_world"][axis]})
        for key in ("bbox_min_world", "bbox_max_world"):
            for axis in (0, 1):
                if current[key][axis] != expected[key][axis]:
                    mismatches.append({"object": obj.name, "field": key + "[" + str(axis) + "]", "expected": expected[key][axis], "actual": current[key][axis]})
        continue
    for key in current:
        if current[key] != expected[key]:
            mismatches.append({"object": obj.name, "field": key, "expected": expected[key], "actual": current[key]})

if target_record is None:
    raise RuntimeError("Target object missing")
target_length = target_record["dimensions_world"][2]
target_center = (target_record["bbox_min_world"][2] + target_record["bbox_max_world"][2]) / 2.0
if abs(target_length - TARGET_LENGTH_M) > 0.0001:
    raise RuntimeError("Target length mismatch: " + str(target_length))
if abs(target_center - TARGET_CENTER_Z_M) > 0.0001:
    raise RuntimeError("Target center mismatch: " + str(target_center))
if mismatches:
    raise RuntimeError("Non-target/target-preservation mismatch: " + json.dumps(mismatches[:10], ensure_ascii=False))

report = {
    "status": "R02_INDEPENDENT_REOPEN_VERIFICATION_PASSED",
    "blender_version": bpy.app.version_string,
    "r01_model": str(R01),
    "r01_sha256": r01_sha,
    "r02_model": str(MODEL),
    "r02_bytes": MODEL.stat().st_size,
    "r02_sha256": r02_sha,
    "asset_collection_objects_including_root": len(objects),
    "asset_parts": len(parts),
    "mesh_parts": sum(1 for o in parts if o.type == "MESH"),
    "font_parts": sum(1 for o in parts if o.type == "FONT"),
    "curve_parts": sum(1 for o in parts if o.type == "CURVE"),
    "target": {
        "name": TARGET,
        "dimensions_world_m": target_record["dimensions_world"],
        "world_min_m": target_record["bbox_min_world"],
        "world_max_m": target_record["bbox_max_world"],
        "center_z_m": round(target_center, 5),
        "material_names": target_record["materials"]
    },
    "non_target_objects_unchanged": True,
    "target_non_z_geometry_and_materials_preserved": True,
    "r01_unchanged": True,
    "blend_saved": False,
    "rendered": False,
    "user_acceptance": False,
    "physical_1_to_1_verified": False
}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("R02_VERIFY=" + json.dumps({
    "status": report["status"],
    "r02_sha256": r02_sha,
    "asset_parts": len(parts),
    "target_dimensions_world_m": target_record["dimensions_world"],
    "target_center_z_m": round(target_center, 5),
    "non_target_objects_unchanged": True,
    "r01_unchanged": True,
    "report": str(REPORT)
}, ensure_ascii=False))
