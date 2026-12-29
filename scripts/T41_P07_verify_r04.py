# Independent read-only verification of the P07 R04 side reflector correction.
import bpy
import json
import hashlib
from pathlib import Path
from mathutils import Vector

ROOT = Path("D:/software/blender/projects")
R01 = ROOT / "models/T41_white_terminal_standalone_r01.blend"
R02 = ROOT / "models/T41_white_terminal_standalone_r02_reflector_fix.blend"
R03 = ROOT / "models/T41_white_terminal_standalone_r03_p06c_photo10_grille_fix.blend"
R04 = ROOT / "models/T41_white_terminal_standalone_r04_p07_reflector_ratio_fix.blend"
R03_AUDIT = ROOT / "reports/T41_P07_side_geometry_audit_R03.json"
REPORT = ROOT / "reports/T41_P07_verify_r04.json"
EXPECTED = {
    R01.name: "2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076",
    R02.name: "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c",
    R03.name: "d8775cba9fe88f555989960bb7a725064332d8ff64b16ce9c7e121c4fe2e1c84",
    R04.name: "7ddf1ea3b6033e2444d4d32762a57e57bc2ebfe06579b6a53fb704bf7ebf001a",
}
TARGET = "T41_R5_marking_red_reflector"
ASSET_NAME = "T41_WHITE_TERMINAL_ASSET"

def sha(path):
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

def geometry_sha(obj):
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

if Path(bpy.data.filepath).resolve() != R04.resolve():
    raise RuntimeError("Unexpected model loaded: " + bpy.data.filepath)
for path in (R01, R02, R03, R04):
    if not path.is_file() or sha(path) != EXPECTED[path.name]:
        raise RuntimeError("Model SHA mismatch: " + str(path))
if not R03_AUDIT.is_file():
    raise FileNotFoundError(str(R03_AUDIT))
audit_sha = sha(R03_AUDIT)
if audit_sha != "4a22c3aa14b27ded73c773029669258a81e318b1d1032cb21e7bec3be3ce13eb":
    raise RuntimeError("R03 side audit report SHA mismatch")
prior = json.loads(R03_AUDIT.read_text(encoding="utf-8"))

asset = bpy.data.collections.get(ASSET_NAME)
if asset is None:
    raise RuntimeError("Robot asset collection missing")
parts = [o for o in asset.all_objects if o.type in {"MESH", "CURVE", "FONT"}]
if len(parts) != 147:
    raise RuntimeError("Unexpected R04 robot asset part count: " + str(len(parts)))
by_name = {o.name: o for o in asset.all_objects}
target = by_name.get(TARGET)
if target is None:
    raise RuntimeError("Reflector target missing")
target_bounds = world_bounds(target)
dims = target_bounds["dimensions_xyz_m"]
center = target_bounds["center_xyz_m"]
if abs(dims[0] - 0.036) > 0.001 or abs(dims[1] - 0.008) > 0.001:
    raise RuntimeError("Reflector X/Y dimensions changed unexpectedly")
if abs(dims[2] - 0.273) > 0.001 or abs(center[2] - 0.705) > 0.001:
    raise RuntimeError("Reflector length/centre does not match photo 13 correction")

old_objects = {item["name"]: item for item in prior["side_objects"]}
side_names = sorted(old_objects.keys())
changed = []
missing = []
for name in side_names:
    if name == TARGET:
        continue
    obj = by_name.get(name)
    if obj is None:
        missing.append(name)
        continue
    current_materials = [m.name if m else None for m in (obj.data.materials if hasattr(obj.data, "materials") else [])]
    old = old_objects[name]
    if geometry_sha(obj) != old["geometry_sha256"] or current_materials != old["materials"]:
        changed.append(name)
if missing or changed:
    raise RuntimeError(json.dumps({"missing": missing, "changed": changed}))

target_materials = [m.name if m else None for m in target.data.materials]
if target_materials != ["T41_PBR_Red_Reflector"]:
    raise RuntimeError("Reflector material assignment changed: " + repr(target_materials))

report = {
    "status": "PASS",
    "model": str(R04),
    "model_sha256": sha(R04),
    "model_bytes": R04.stat().st_size,
    "R01_sha256": sha(R01),
    "R02_sha256": sha(R02),
    "R03_sha256": sha(R03),
    "protected_baselines_unchanged": True,
    "asset_parts": len(parts),
    "reflector": {
        "bounds": target_bounds,
        "materials": target_materials,
        "height_ratio_to_marking_panel": round(dims[2] / 1.81, 6),
        "photo13_estimated_ratio": 0.14
    },
    "side_objects_compared_to_R03": len(side_names) - 1,
    "non_target_side_objects_changed": changed,
    "non_target_side_objects_missing": missing,
    "materials_modified": False,
    "textures_modified": False,
    "render_performed": False,
    "blend_saved": False,
    "user_acceptance": False,
    "physical_1_to_1_verified": False
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("P07_R04_VERIFY=" + json.dumps({
    "status": report["status"],
    "model_sha256": report["model_sha256"],
    "protected_baselines_unchanged": True,
    "asset_parts": len(parts),
    "reflector_dimensions": dims,
    "reflector_center": center,
    "side_objects_compared": report["side_objects_compared_to_R03"],
    "report": str(REPORT),
    "report_bytes": REPORT.stat().st_size,
    "report_sha256": sha(REPORT)
}, ensure_ascii=False))
