# T41 P07: read-only side-panel and side-marking geometry audit.
# Run against R02 and R03 separately. Does not render, alter, or save either Blend.
import bpy
import hashlib
import json
import re
from pathlib import Path
from mathutils import Vector

ROOT = Path("D:/software/blender/projects")
R02 = ROOT / "models/T41_white_terminal_standalone_r02_reflector_fix.blend"
R03 = ROOT / "models/T41_white_terminal_standalone_r03_p06c_photo10_grille_fix.blend"
EXPECTED = {
    R02.name: "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c",
    R03.name: "d8775cba9fe88f555989960bb7a725064332d8ff64b16ce9c7e121c4fe2e1c84",
}
PHOTO12 = ROOT / "_T40_source/T40/source/user_photos/02_\u767d\u8272\u81ea\u52a9\u7f34\u8d39\u7ec8\u7aef/12_white_terminal_side_door.webp"
PHOTO13 = ROOT / "_T40_source/T40/source/user_photos/02_\u767d\u8272\u81ea\u52a9\u7f34\u8d39\u7ec8\u7aef/13_white_terminal_side_marking.jpg"
ASSET_NAME = "T41_WHITE_TERMINAL_ASSET"
PATTERN = re.compile(r"(marking|service|power_cable|reflector|arrow|hinge|handle|fitting|blue_strip|grille|sensor|door|side_marking)", re.I)
EXPECTED_OBJECTS = [
    "T41_R5_marking_panel",
    "T41_R5_marking_grille_dark",
    "T41_R7_marking_grille_fine_mesh",
    "T41_R5_marking_module_surround",
    "T41_R5_marking_lower_inset",
    "T41_WHITE_01_side_marking_text",
    "T41_R5_marking_arrow",
    "T41_R5_marking_red_reflector",
    "T41_R5_service_dark_door",
    "T41_R5_service_door_frame",
    "T41_R5_service_central_seam",
    "T41_R5_service_handle",
    "T41_R5_service_blue_strip",
    "T41_R18_power_cable_loop",
]

def file_sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def world_bounds(obj):
    points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    mins = [min(p[i] for p in points) for i in range(3)]
    maxs = [max(p[i] for p in points) for i in range(3)]
    return {
        "min_xyz_m": [round(float(v), 6) for v in mins],
        "max_xyz_m": [round(float(v), 6) for v in maxs],
        "center_xyz_m": [round(float((mins[i] + maxs[i]) / 2), 6) for i in range(3)],
        "dimensions_xyz_m": [round(float(maxs[i] - mins[i]), 6) for i in range(3)],
    }

def geometry_signature(obj):
    payload = {
        "type": obj.type,
        "matrix_world": [[round(float(v), 9) for v in row] for row in obj.matrix_world],
    }
    if obj.type == "MESH":
        mesh = obj.data
        payload.update({
            "vertices": [[round(float(c), 9) for c in v.co] for v in mesh.vertices],
            "edges": [list(e.vertices) for e in mesh.edges],
            "polygons": [list(p.vertices) for p in mesh.polygons],
            "material_indices": [p.material_index for p in mesh.polygons],
        })
    elif obj.type == "FONT":
        payload.update({
            "body": obj.data.body,
            "size": round(float(obj.data.size), 9),
            "align_x": obj.data.align_x,
            "align_y": obj.data.align_y,
            "extrude": round(float(obj.data.extrude), 9),
            "bevel_depth": round(float(obj.data.bevel_depth), 9),
        })
    elif obj.type == "CURVE":
        payload.update({
            "dimensions": obj.data.dimensions,
            "bevel_depth": round(float(obj.data.bevel_depth), 9),
            "splines": [{
                "type": spline.type,
                "points": [[round(float(c), 9) for c in p.co] for p in (spline.points if spline.type == "POLY" else spline.bezier_points)]
            } for spline in obj.data.splines],
        })
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

model = Path(bpy.data.filepath).resolve()
if model.name not in EXPECTED or model not in (R02.resolve(), R03.resolve()):
    raise RuntimeError("Unexpected Blend loaded: " + str(model))
before_sha = file_sha(model)
if before_sha != EXPECTED[model.name]:
    raise RuntimeError("Model SHA mismatch: " + before_sha)
baseline_sha = file_sha(R02)
working_sha = file_sha(R03)
if baseline_sha != EXPECTED[R02.name] or working_sha != EXPECTED[R03.name]:
    raise RuntimeError("R02/R03 protected baseline SHA mismatch")

asset = bpy.data.collections.get(ASSET_NAME)
if asset is None:
    raise RuntimeError("Missing robot asset collection: " + ASSET_NAME)
asset_parts = [o for o in asset.all_objects if o.type in {"MESH", "CURVE", "FONT"}]
objects = sorted([o for o in asset.all_objects if PATTERN.search(o.name)], key=lambda o: o.name)
by_name = {o.name: o for o in asset.all_objects}
missing = [name for name in EXPECTED_OBJECTS if name not in by_name]

records = []
for obj in objects:
    item = {
        "name": obj.name,
        "type": obj.type,
        "bounds": world_bounds(obj),
        "geometry_sha256": geometry_signature(obj),
        "materials": [m.name if m else None for m in (obj.data.materials if hasattr(obj.data, "materials") else [])],
    }
    if obj.type == "MESH":
        item.update({
            "vertices": len(obj.data.vertices),
            "edges": len(obj.data.edges),
            "polygons": len(obj.data.polygons),
        })
    elif obj.type == "FONT":
        item["text"] = obj.data.body
    records.append(item)

required = {}
for name in EXPECTED_OBJECTS:
    obj = by_name.get(name)
    required[name] = None if obj is None else {
        "type": obj.type,
        "bounds": world_bounds(obj),
        "geometry_sha256": geometry_signature(obj),
    }

if not PHOTO12.is_file() or not PHOTO13.is_file():
    raise FileNotFoundError("Photo 12 or 13 missing")
photo_hashes = {
    "photo12_service_side": file_sha(PHOTO12),
    "photo13_marking_side": file_sha(PHOTO13),
}
if photo_hashes["photo12_service_side"] != "e95b999c00c6008ca1d4d5ddf48e854e482f6e81c931520ad6fa5b48e60754c9":
    raise RuntimeError("Photo 12 hash mismatch")
if photo_hashes["photo13_marking_side"] != "7e5996a8d7675a051e6b4ed131d405366a02e88d5c8ee25ceec6c9d8c54bd5bc":
    raise RuntimeError("Photo 13 hash mismatch")

report_path = ROOT / "reports" / ("T41_P07_side_geometry_audit_" + ("R03" if model == R03.resolve() else "R02") + ".json")
report = {
    "status": "P07_SIDE_GEOMETRY_READ_ONLY_AUDIT_COMPLETE",
    "model": str(model),
    "model_sha256_before": before_sha,
    "model_sha256_after": file_sha(model),
    "r02_baseline_sha256": baseline_sha,
    "r03_working_sha256": working_sha,
    "robot_asset_parts": len(asset_parts),
    "scope_object_count": len(records),
    "missing_expected_objects": missing,
    "source_photos": photo_hashes,
    "render_performed": False,
    "blend_saved": False,
    "geometry_modified": False,
    "materials_modified": False,
    "required_side_objects": required,
    "side_objects": records,
    "report_path": str(report_path),
}
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("P07_SIDE_AUDIT=" + json.dumps({
    "status": report["status"],
    "model": str(model),
    "model_sha256": before_sha,
    "r02_baseline_sha256": baseline_sha,
    "r03_working_sha256": working_sha,
    "robot_asset_parts": len(asset_parts),
    "scope_object_count": len(records),
    "missing_expected_objects": missing,
    "report_path": str(report_path),
    "report_bytes": report_path.stat().st_size,
    "report_sha256": file_sha(report_path),
}, ensure_ascii=False))
