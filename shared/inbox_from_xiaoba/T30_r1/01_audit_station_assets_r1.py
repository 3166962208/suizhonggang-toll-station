from pathlib import Path
from collections import Counter, defaultdict
import bpy
import json
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Project root not found from script path")

INPUT = ROOT / "models" / "T29_silver_sedan_materials_refined.blend"
REPORT = ROOT / "logs" / "T30_station_asset_audit.json"
RENDER = ROOT / "renders" / "T30_station_overview.png"
if not INPUT.is_file():
    raise RuntimeError("Missing input model: " + str(INPUT))
if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Loaded model is not the expected T29 model")

scene = bpy.context.scene
base_count = len(scene.objects)
mesh_objects = [o for o in scene.objects if o.type == "MESH"]

def world_bounds(obj):
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    lo = [min(v[i] for v in pts) for i in range(3)]
    hi = [max(v[i] for v in pts) for i in range(3)]
    return lo, hi

def classify(name):
    n = name.lower()
    if n.startswith(tuple("t%d_" % i for i in range(17, 30))):
        return "vehicle"
    if any(k in n for k in ("toll_booth", "tollbooth", "booth", "service_frame")):
        return "toll_booth"
    if any(k in n for k in ("ats", "self_service", "card_reader", "ticket_machine")):
        return "ats_terminal"
    if any(k in n for k in ("barrier", "gate_arm", "boom_arm", "toll_arm")):
        return "barrier_gate"
    if any(k in n for k in ("etc", "antenna", "reader")):
        return "etc_reader"
    if any(k in n for k in ("fee_display", "fare_display", "toll_display", "fee_screen")):
        return "fee_display"
    if any(k in n for k in ("lpr", "license_plate", "camera_pole", "cctv")):
        return "lpr_camera"
    if any(k in n for k in ("signal", "indicator", "traffic_light")):
        return "lane_signal"
    if any(k in n for k in ("arrow", "marking", "stop_line", "lane_line", "chevron", "stripe")):
        return "road_marking"
    if any(k in n for k in ("truss", "gantry", "canopy", "roof", "column", "pillar", "beam")):
        return "canopy_structure"
    if any(k in n for k in ("bollard", "delineator", "curb", "island", "reflector_post")):
        return "island_safety"
    if any(k in n for k in ("road", "asphalt", "pavement", "ground", "terrain")):
        return "road_surface"
    return "other"

records = []
group_counts = Counter()
group_bounds = {}
group_points = defaultdict(list)
for obj in scene.objects:
    category = classify(obj.name)
    group_counts[category] += 1
    mats = [slot.material.name for slot in obj.material_slots if slot.material]
    rec = {
        "name": obj.name,
        "type": obj.type,
        "category_by_name": category,
        "location": [round(float(v), 4) for v in obj.location],
        "dimensions": [round(float(v), 4) for v in obj.dimensions],
        "materials": mats,
        "hide_render": bool(obj.hide_render)
    }
    if obj.type == "MESH":
        lo, hi = world_bounds(obj)
        rec["world_bounds"] = {
            "min": [round(float(v), 4) for v in lo],
            "max": [round(float(v), 4) for v in hi]
        }
        group_points[category].append((lo, hi))
    records.append(rec)

for category, pairs in group_points.items():
    lo = [min(pair[0][i] for pair in pairs) for i in range(3)]
    hi = [max(pair[1][i] for pair in pairs) for i in range(3)]
    group_bounds[category] = {
        "min": [round(float(v), 4) for v in lo],
        "max": [round(float(v), 4) for v in hi]
    }

required = [
    "canopy_structure", "toll_booth", "ats_terminal", "barrier_gate",
    "etc_reader", "fee_display", "lpr_camera", "road_marking", "vehicle"
]
presence = {
    key: {"count": int(group_counts.get(key, 0)), "detected": group_counts.get(key, 0) > 0}
    for key in required
}

# Frame the overview from elevated physical assets; flat ground planes are excluded.
frame_points = []
for obj in mesh_objects:
    if obj.hide_render:
        continue
    lo, hi = world_bounds(obj)
    dims = [hi[i] - lo[i] for i in range(3)]
    if hi[2] <= 0.25 or max(dims) > 100:
        continue
    if dims[2] < 0.06 and dims[0] * dims[1] > 80:
        continue
    frame_points.extend([lo, hi])
if not frame_points:
    raise RuntimeError("No elevated mesh geometry available for overview framing")
REPORT.parent.mkdir(parents=True, exist_ok=True)
RENDER.parent.mkdir(parents=True, exist_ok=True)

bmin = [min(p[i] for p in frame_points) for i in range(3)]
bmax = [max(p[i] for p in frame_points) for i in range(3)]
span = [max(1.0, bmax[i] - bmin[i]) for i in range(3)]
target = Vector(((bmin[0] + bmax[0]) / 2, (bmin[1] + bmax[1]) / 2,
                 bmin[2] + span[2] * 0.42))
cam_data = bpy.data.cameras.new("T30_Temporary_Overview_Camera")
cam = bpy.data.objects.new("T30_Temporary_Overview_Camera", cam_data)
scene.collection.objects.link(cam)
old_camera = scene.camera
old_render = (
    scene.render.filepath, scene.render.resolution_x, scene.render.resolution_y,
    scene.render.resolution_percentage, scene.render.image_settings.file_format
)
old_samples = scene.cycles.samples if scene.render.engine == "CYCLES" else None
render_ok = False
try:
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = max(span[0] + span[1] * 0.55, span[1] * 0.95, 20.0) * 1.25
    cam.location = target + Vector((span[0] * 0.9, -span[1] * 0.95, max(8.0, span[2] * 1.15)))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = str(RENDER)
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = 1400
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 70
    if old_samples is not None:
        scene.cycles.samples = min(old_samples, 24)
    bpy.ops.render.render(write_still=True)
    render_ok = RENDER.is_file() and RENDER.stat().st_size > 0
finally:
    scene.camera = old_camera
    (scene.render.filepath, scene.render.resolution_x, scene.render.resolution_y,
     scene.render.resolution_percentage, scene.render.image_settings.file_format) = old_render
    if old_samples is not None:
        scene.cycles.samples = old_samples
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data)

if len(scene.objects) != base_count:
    raise RuntimeError("Temporary overview camera cleanup failed")

REPORT.parent.mkdir(parents=True, exist_ok=True)
RENDER.parent.mkdir(parents=True, exist_ok=True)
report = {
    "stage": "T30_r1",
    "purpose": "non_destructive_station_asset_inventory_and_overview",
    "input_model": str(INPUT.relative_to(ROOT)),
    "model_saved": False,
    "base_objects": base_count,
    "total_objects_after": len(scene.objects),
    "mesh_objects": len(mesh_objects),
    "category_counts": {k: int(v) for k, v in sorted(group_counts.items())},
    "required_equipment_name_detection": presence,
    "category_world_bounds": group_bounds,
    "overview_frame_bounds": {"min": bmin, "max": bmax, "span": span},
    "overview_render": str(RENDER.relative_to(ROOT)),
    "overview_render_ok": render_ok,
    "classification_note": "Name-based inventory only; counts do not prove functional or geometric correctness.",
    "objects": records,
    "validation_passed": len(scene.objects) == base_count and render_ok
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("T30 AUDIT COMPLETED", json.dumps({
    "objects": base_count, "meshes": len(mesh_objects),
    "category_counts": report["category_counts"],
    "render_ok": render_ok, "validation_passed": report["validation_passed"]
}, ensure_ascii=False))
if not report["validation_passed"]:
    raise RuntimeError("T30 validation failed; inspect report and render")
