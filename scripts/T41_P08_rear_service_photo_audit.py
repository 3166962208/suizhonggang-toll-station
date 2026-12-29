# P08 read-only audit of rear and service-side visible hardware on R03/R04.
# No render, no geometry edit, no Blend save.
import bpy
import hashlib
import json
import re
from pathlib import Path
from mathutils import Vector

ROOT = Path("D:/software/blender/projects")
R01 = ROOT / "models/T41_white_terminal_standalone_r01.blend"
R02 = ROOT / "models/T41_white_terminal_standalone_r02_reflector_fix.blend"
R03 = ROOT / "models/T41_white_terminal_standalone_r03_p06c_photo10_grille_fix.blend"
R04 = ROOT / "models/T41_white_terminal_standalone_r04_p07_reflector_ratio_fix.blend"
PHOTO11 = ROOT / "_T40_source/T40/renders/source_11_rear_converted.png"
PHOTO12 = ROOT / "renders/source_12_side_converted.png"
PHOTO11_ORIGINAL = ROOT / "_T40_source/T40/source/user_photos/02_\u767d\u8272\u81ea\u52a9\u7f34\u8d39\u7ec8\u7aef/11_white_terminal_rear.webp"
PHOTO12_ORIGINAL = ROOT / "_T40_source/T40/source/user_photos/02_\u767d\u8272\u81ea\u52a9\u7f34\u8d39\u7ec8\u7aef/12_white_terminal_side_door.webp"
REAR_RENDER = ROOT / "renders/T41_robot_only_p05/rear_shell_r02.png"
SERVICE_RENDER = ROOT / "renders/T41_robot_only_p05/service_shell_r02.png"
ASSET_NAME = "T41_WHITE_TERMINAL_ASSET"
EXPECTED = {
    R01.name: "2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076",
    R02.name: "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c",
    R03.name: "d8775cba9fe88f555989960bb7a725064332d8ff64b16ce9c7e121c4fe2e1c84",
    R04.name: "7ddf1ea3b6033e2444d4d32762a57e57bc2ebfe06579b6a53fb704bf7ebf001a",
}
PHOTO_HASHES = {
    PHOTO11_ORIGINAL.name: "bccbec952bcb2c83712e005a0c3a8a68cf5d5f37d81263c34046942a9dcaf196",
    PHOTO12_ORIGINAL.name: "e95b999c00c6008ca1d4d5ddf48e854e482f6e81c931520ad6fa5b48e60754c9",
}
PATTERN = re.compile(
    r"(rear|service|door|hinge|handle|lock|latch|fitting|seam|access|port|connector|socket|usb|ethernet|power|cable|vent|grille|fan|filter|screw|bolt)",
    re.I,
)
EXPECTED_OBJECTS = [
    "T41_R5_rear_upper_door",
    "T41_R5_rear_lower_door",
    "T41_R5_rear_upper_gap",
    "T41_R5_rear_lower_gap",
    "T41_R5_rear_upper_handle",
    "T41_R5_rear_lower_handle",
    "T41_R5_rear_upper_lock_plate",
    "T41_R5_rear_lower_lock_plate",
    "T41_R5_rear_upper_hinge_0",
    "T41_R5_rear_upper_hinge_1",
    "T41_R5_rear_lower_hinge_0",
    "T41_R5_rear_lower_hinge_1",
    "T41_R5_rear_upper_hinge_pin_0",
    "T41_R5_rear_upper_hinge_pin_1",
    "T41_R5_rear_lower_hinge_pin_0",
    "T41_R5_rear_lower_hinge_pin_1",
    "T41_R5_service_dark_door",
    "T41_R5_service_door_frame",
    "T41_R5_service_central_seam",
    "T41_R5_service_handle",
    "T41_R5_service_handle_plate",
    "T41_R5_service_blue_strip",
    "T41_R5_service_left_fitting_0",
    "T41_R5_service_left_fitting_1",
    "T41_R5_service_left_fitting_2",
    "T41_R5_service_right_fitting_0",
    "T41_R5_service_right_fitting_1",
    "T41_R5_service_right_fitting_2",
]

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def file_record(path):
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": sha(path)}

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
        "name": obj.name,
        "type": obj.type,
        "matrix_world": [[round(float(v), 9) for v in row] for row in obj.matrix_world],
        "materials": [m.name if m else None for m in (obj.data.materials if hasattr(obj.data, "materials") else [])],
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
        payload.update({"body": obj.data.body, "size": round(float(obj.data.size), 9)})
    elif obj.type == "CURVE":
        payload.update({
            "dimensions": obj.data.dimensions,
            "splines": [{
                "type": spline.type,
                "points": [[round(float(c), 9) for c in p.co] for p in (spline.points if spline.type == "POLY" else spline.bezier_points)]
            } for spline in obj.data.splines],
        })
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

model = Path(bpy.data.filepath).resolve()
if model not in (R02.resolve(), R03.resolve(), R04.resolve()):
    raise RuntimeError("Unexpected model loaded: " + str(model))
for path, expected in ((R01, EXPECTED[R01.name]), (R02, EXPECTED[R02.name]), (R03, EXPECTED[R03.name]), (R04, EXPECTED[R04.name])):
    if not path.is_file() or sha(path) != expected:
        raise RuntimeError("Protected baseline SHA mismatch: " + str(path))
for path in (PHOTO11_ORIGINAL, PHOTO12_ORIGINAL, PHOTO11, PHOTO12, REAR_RENDER, SERVICE_RENDER):
    if not path.is_file():
        raise FileNotFoundError(str(path))
for path in (PHOTO11_ORIGINAL, PHOTO12_ORIGINAL):
    if sha(path) != PHOTO_HASHES[path.name]:
        raise RuntimeError("Original source photo SHA mismatch: " + str(path))

asset = bpy.data.collections.get(ASSET_NAME)
if asset is None:
    raise RuntimeError("Missing robot asset collection")
parts = [o for o in asset.all_objects if o.type in {"MESH", "CURVE", "FONT"}]
by_name = {o.name: o for o in asset.all_objects}
missing = [name for name in EXPECTED_OBJECTS if name not in by_name]
matches = sorted([o for o in asset.all_objects if PATTERN.search(o.name)], key=lambda o: o.name)

rear_objects = [o for o in matches if re.search(r"(rear|back)", o.name, re.I)]
service_objects = [o for o in matches if re.search(r"service", o.name, re.I)]
interface_objects = [o for o in matches if re.search(r"(port|connector|socket|usb|ethernet|power)", o.name, re.I)]
records = []
for obj in matches:
    item = {
        "name": obj.name,
        "type": obj.type,
        "bounds": world_bounds(obj),
        "geometry_sha256": geometry_signature(obj),
        "materials": [m.name if m else None for m in (obj.data.materials if hasattr(obj.data, "materials") else [])],
        "source_reference": obj.get("source_reference"),
    }
    if obj.type == "MESH":
        item.update({
            "vertices": len(obj.data.vertices),
            "edges": len(obj.data.edges),
            "polygons": len(obj.data.polygons),
        })
    records.append(item)

scope_hashes = {item["name"]: item["geometry_sha256"] for item in records if re.search(r"(rear|back|service)", item["name"], re.I)}
scope_payload = json.dumps(scope_hashes, sort_keys=True, separators=(",", ":")).encode("utf-8")
scope_sha = hashlib.sha256(scope_payload).hexdigest()

report_path = ROOT / "reports" / ("T41_P08_rear_service_audit_" + ("R04" if model == R04.resolve() else ("R03" if model == R03.resolve() else "R02")) + ".json")
report = {
    "status": "P08_READ_ONLY_REAR_SERVICE_AUDIT_COMPLETE",
    "model": str(model),
    "model_sha256": sha(model),
    "model_bytes": model.stat().st_size,
    "protected_baselines": {
        "R01_sha256": sha(R01),
        "R02_sha256": sha(R02),
        "R03_sha256": sha(R03),
        "R04_sha256": sha(R04),
        "all_unchanged": True
    },
    "robot_asset_parts": len(parts),
    "keyword_object_count": len(matches),
    "rear_back_object_count": len(rear_objects),
    "service_object_count": len(service_objects),
    "interface_candidate_count": len(interface_objects),
    "missing_expected_objects": missing,
    "rear_service_geometry_signature_sha256": scope_sha,
    "source_photos": {
        "photo11_original": file_record(PHOTO11_ORIGINAL),
        "photo12_original": file_record(PHOTO12_ORIGINAL),
        "photo11_converted": file_record(PHOTO11),
        "photo12_converted": file_record(PHOTO12),
    },
    "existing_renders": {
        "rear_R02": file_record(REAR_RENDER),
        "service_R02": file_record(SERVICE_RENDER),
        "new_render_created": False
    },
    "interface_candidates": [o.name for o in interface_objects],
    "expected_objects": {
        name: None if name not in by_name else {
            "type": by_name[name].type,
            "bounds": world_bounds(by_name[name]),
            "geometry_sha256": geometry_signature(by_name[name]),
            "materials": [m.name if m else None for m in (by_name[name].data.materials if hasattr(by_name[name].data, "materials") else [])],
        } for name in EXPECTED_OBJECTS
    },
    "matched_objects": records,
    "render_performed": False,
    "blend_saved": False,
    "geometry_modified": False,
    "materials_modified": False,
    "textures_modified": False,
    "paid_assets_used": False,
    "report_path": str(report_path)
}
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("P08_AUDIT=" + json.dumps({
    "status": report["status"],
    "model": str(model),
    "model_sha256": report["model_sha256"],
    "asset_parts": len(parts),
    "keyword_object_count": len(matches),
    "rear_back_object_count": len(rear_objects),
    "service_object_count": len(service_objects),
    "interface_candidate_count": len(interface_objects),
    "missing_expected_objects": missing,
    "rear_service_geometry_signature_sha256": scope_sha,
    "report_path": str(report_path),
    "report_bytes": report_path.stat().st_size,
    "report_sha256": sha(report_path)
}, ensure_ascii=False))
