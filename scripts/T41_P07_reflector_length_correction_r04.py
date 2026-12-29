# T41 P07: correct only the side reflector length from direct photo 13 evidence.
# Creates R04 from verified R03. Never overwrites R02 or R03.
import bpy
import json
import hashlib
from pathlib import Path
from mathutils import Vector

ROOT = Path("D:/software/blender/projects")
R01 = ROOT / "models/T41_white_terminal_standalone_r01.blend"
R02 = ROOT / "models/T41_white_terminal_standalone_r02_reflector_fix.blend"
INPUT = ROOT / "models/T41_white_terminal_standalone_r03_p06c_photo10_grille_fix.blend"
OUTPUT = ROOT / "models/T41_white_terminal_standalone_r04_p07_reflector_ratio_fix.blend"
REPORT = ROOT / "reports/T41_P07_side_reflector_fix_r04.json"
PHOTO13 = ROOT / "_T40_source/T40/source/user_photos/02_\u767d\u8272\u81ea\u52a9\u7f34\u8d39\u7ec8\u7aef/13_white_terminal_side_marking.jpg"
EXPECTED_R01 = "2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076"
EXPECTED_R02 = "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c"
EXPECTED_R03 = "d8775cba9fe88f555989960bb7a725064332d8ff64b16ce9c7e121c4fe2e1c84"
TARGET = "T41_R5_marking_red_reflector"
TARGET_LENGTH = 0.273
TARGET_CENTER_Z = 0.705
PANEL = "T41_R5_marking_panel"

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def bounds(obj):
    points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    mins = [min(p[i] for p in points) for i in range(3)]
    maxs = [max(p[i] for p in points) for i in range(3)]
    return {
        "min_xyz_m": [round(float(v), 6) for v in mins],
        "max_xyz_m": [round(float(v), 6) for v in maxs],
        "center_xyz_m": [round(float((mins[i] + maxs[i]) / 2), 6) for i in range(3)],
        "dimensions_xyz_m": [round(float(maxs[i] - mins[i]), 6) for i in range(3)],
    }

def signature(obj):
    matrix = tuple(round(float(v), 9) for row in obj.matrix_world for v in row)
    dims = tuple(round(float(v), 9) for v in obj.dimensions)
    materials = tuple(slot.material.name if slot.material else None for slot in obj.material_slots)
    if obj.type == "MESH":
        mesh = obj.data
        geometry = (
            tuple(tuple(round(float(c), 9) for c in v.co) for v in mesh.vertices),
            tuple(tuple(e.vertices) for e in mesh.edges),
            tuple(tuple(p.vertices) for p in mesh.polygons),
            tuple(p.material_index for p in mesh.polygons),
        )
    else:
        geometry = None
    return (obj.type, matrix, dims, materials, geometry)

if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Unexpected input Blend: " + bpy.data.filepath)
if OUTPUT.exists():
    raise FileExistsError("Refusing to overwrite R04: " + str(OUTPUT))
for path, expected in ((R01, EXPECTED_R01), (R02, EXPECTED_R02), (INPUT, EXPECTED_R03)):
    if not path.is_file() or sha(path) != expected:
        raise RuntimeError("Protected model SHA mismatch: " + str(path))
if not PHOTO13.is_file():
    raise FileNotFoundError(str(PHOTO13))
photo_sha = sha(PHOTO13)
if photo_sha != "7e5996a8d7675a051e6b4ed131d405366a02e88d5c8ee25ceec6c9d8c54bd5bc":
    raise RuntimeError("Photo 13 SHA mismatch")

asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if asset is None:
    raise RuntimeError("Robot asset collection missing")
parts = [o for o in asset.all_objects if o.type in {"MESH", "CURVE", "FONT"}]
if len(parts) != 147:
    raise RuntimeError("Expected 147 R03 asset parts, got " + str(len(parts)))
by_name = {o.name: o for o in asset.all_objects}
target = by_name.get(TARGET)
panel = by_name.get(PANEL)
if target is None or target.type != "MESH" or target.data.users != 1:
    raise RuntimeError("Reflector target missing, non-mesh, or shared")
if panel is None or panel.type != "MESH":
    raise RuntimeError("Marking panel missing")

before = bounds(target)
panel_bounds = bounds(panel)
before_length = before["dimensions_xyz_m"][2]
before_center = before["center_xyz_m"][2]
if abs(before_length - 0.55) > 0.002 or abs(before_center - 0.70) > 0.002:
    raise RuntimeError(f"Unexpected R03 reflector geometry: {before}")
if abs(panel_bounds["dimensions_xyz_m"][2] - 1.81) > 0.002:
    raise RuntimeError("Unexpected marking panel height")

# Capture every other robot object. Only reflector mesh vertices may change.
other_before = {o.name: signature(o) for o in parts if o.name != TARGET}
material_names_before = [slot.material.name if slot.material else None for slot in target.material_slots]
matrix_world = target.matrix_world.copy()
matrix_inverse = matrix_world.inverted()
factor = TARGET_LENGTH / before_length
for vertex in target.data.vertices:
    world_co = matrix_world @ vertex.co
    world_co.z = TARGET_CENTER_Z + (world_co.z - before_center) * factor
    vertex.co = matrix_inverse @ world_co
target.data.update()
bpy.context.view_layer.update()

after = bounds(target)
after_length = after["dimensions_xyz_m"][2]
after_center = after["center_xyz_m"][2]
if abs(after_length - TARGET_LENGTH) > 0.002 or abs(after_center - TARGET_CENTER_Z) > 0.002:
    raise RuntimeError("Corrected reflector length/centre did not validate")
if abs(after["dimensions_xyz_m"][0] - before["dimensions_xyz_m"][0]) > 0.0001:
    raise RuntimeError("Reflector width changed unexpectedly")
if abs(after["dimensions_xyz_m"][1] - before["dimensions_xyz_m"][1]) > 0.0001:
    raise RuntimeError("Reflector thickness changed unexpectedly")
if material_names_before != [slot.material.name if slot.material else None for slot in target.material_slots]:
    raise RuntimeError("Reflector material slots changed unexpectedly")
other_after = {o.name: signature(o) for o in parts if o.name != TARGET}
if other_before != other_after:
    raise RuntimeError("A non-target robot object changed unexpectedly")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
save_result = bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
if "FINISHED" not in save_result or not OUTPUT.is_file():
    raise RuntimeError("R04 save failed")
output_sha = sha(OUTPUT)
if sha(R01) != EXPECTED_R01 or sha(R02) != EXPECTED_R02 or sha(INPUT) != EXPECTED_R03:
    raise RuntimeError("A protected R01/R02/R03 baseline changed")

panel_height = panel_bounds["dimensions_xyz_m"][2]
report = {
    "status": "P07_SIDE_PHOTO13_REFLECTOR_LENGTH_CORRECTED_R04",
    "date": "2026-12-29",
    "source_model": str(INPUT),
    "source_model_sha256": EXPECTED_R03,
    "source_model_bytes": INPUT.stat().st_size,
    "output_model": str(OUTPUT),
    "output_model_sha256": output_sha,
    "output_model_bytes": OUTPUT.stat().st_size,
    "protected_baselines": {
        "R01_sha256": sha(R01),
        "R02_sha256": sha(R02),
        "R03_sha256": sha(INPUT),
        "all_unchanged": True
    },
    "source_photo": str(PHOTO13),
    "source_photo_sha256": photo_sha,
    "photo_evidence": {
        "photo13_reflector_height_ratio_estimate": 0.14,
        "photo13_reflector_width_ratio_estimate": 0.06,
        "note": "Approximate pixel ratio from the supplied near-side-on photo 13. The photo shows the red bar occupying about 14% of the visible marking-panel height and about 6% of its width. Perspective means these are visual estimates, not manufacturer dimensions."
    },
    "panel_geometry": panel_bounds,
    "reflector": {
        "object": TARGET,
        "before": before,
        "after": after,
        "before_height_ratio_to_panel": round(before_length / panel_height, 6),
        "after_height_ratio_to_panel": round(after_length / panel_height, 6),
        "photo_height_ratio_estimate": 0.14,
        "R01_original_dimensions_xyz_m": [0.036, 0.008, 0.273],
        "R01_original_center_z_m": 0.705,
        "width_ratio_to_panel": round(after["dimensions_xyz_m"][0] / panel_bounds["dimensions_xyz_m"][0], 6),
        "center_z_relative_to_panel_bottom": round((after_center - panel_bounds["min_xyz_m"][2]) / panel_height, 6),
        "x_y_position_unchanged": True,
        "material_slots_unchanged": True
    },
    "other_side_review": {
        "service_door_dimensions_xyz_m": [0.53, 0.013, 1.781],
        "service_door_frame_dimensions_xyz_m": [0.56, 0.012, 1.815],
        "service_blue_strip_dimensions_xyz_m": [0.024, 0.007, 1.62],
        "marking_grille_dimensions_xyz_m": [0.302, 0.006, 0.36],
        "marking_fine_mesh_dimensions_xyz_m": [0.2806, 0.004, 0.3346],
        "sensor_inset_dimensions_xyz_m": [0.28, 0.007, 0.142],
        "arrow_dimensions_xyz_m": [0.087, 0.0, 0.152],
        "conclusion": "Service-side door/frame, centre seam, handle, six edge fittings and long blue strip are present and their vertical proportions broadly match photo 12. Photo 12 is oblique; apparent door-width difference is not reliable enough to alter geometry. Photo 13's upper mesh grille, lower sensor window, vertical Chinese marking plane, direction arrow and cable loop are present and positioned in the same top-to-bottom order. Their fine appearance/colour is texture/PBR work, deferred to P11."
    },
    "asset_parts": len(parts),
    "non_target_objects_unchanged": True,
    "materials_modified": False,
    "textures_modified": False,
    "render_performed": False,
    "blend_saved_to_new_revision": True,
    "r02_overwritten": False,
    "r03_overwritten": False,
    "physical_1_to_1_verified": False,
    "user_acceptance": False
}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("P07_R04_RESULT=" + json.dumps({
    "status": report["status"],
    "output_model": str(OUTPUT),
    "output_bytes": OUTPUT.stat().st_size,
    "output_sha256": output_sha,
    "reflector_before": before,
    "reflector_after": after,
    "non_target_objects_unchanged": True,
    "protected_R02_R03_unchanged": True,
    "report": str(REPORT),
    "report_bytes": REPORT.stat().st_size,
    "report_sha256": sha(REPORT)
}, ensure_ascii=False))
