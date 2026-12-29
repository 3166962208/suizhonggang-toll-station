# T41 R21 Phase 12B: final-quality lane_05 overview render from R21b.
# Temporary camera and visibility isolation only; no model save.
import bpy, os, json, hashlib, time
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_lane05_prototype_r21b.blend")
OUT = os.path.join(ROOT, "renders", "T41_R21", "11_lane05_overview_final.png")
REPORT = os.path.join(ROOT, "reports", "T41_R21_phase12b_overview_final.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def bounds(obj):
    if obj.type not in {"MESH", "CURVE", "FONT", "SURFACE", "META"}:
        return None
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    if not corners:
        return None
    return {"min":[min(v[i] for v in corners) for i in range(3)],
            "max":[max(v[i] for v in corners) for i in range(3)]}

def intersects_region(b):
    if not b:
        return False
    return not (b["max"][0] < -8.0 or b["min"][0] > 1.5 or
                b["max"][1] < -22.0 or b["min"][1] > 5.0)

bpy.ops.wm.open_mainfile(filepath=MODEL)
model_hash = sha256(MODEL)
scene = bpy.context.scene
robot_collection = bpy.data.collections.get("T41_WHITE_TERMINAL")
rig_collection = bpy.data.collections.get("T41_R11_RENDER_RIG")

kept, hidden = [], []
for obj in scene.objects:
    n = obj.name.lower()
    in_robot = bool(robot_collection and robot_collection in obj.users_collection)
    in_rig = bool(rig_collection and rig_collection in obj.users_collection)
    is_lane = n.startswith("lane_05__")
    is_island = n.startswith("island_04__") or n.startswith("island_05__")
    is_vehicle = n.startswith("vehicle_01__")
    is_road = n.startswith("road__")
    b = bounds(obj)
    is_local_overhead = bool(b and intersects_region(b) and b["max"][2] > 3.1 and
                             not is_lane and not is_island and not in_robot and not in_rig)
    keep = in_robot or in_rig or is_lane or is_island or is_vehicle or is_road or is_local_overhead
    obj.hide_render = not keep
    (kept if keep else hidden).append(obj.name)

cam_data = bpy.data.cameras.new("T41_R21B_LANE05_OVERVIEW_FINAL_TEMP")
cam_data.lens = 35.0
cam_data.sensor_width = 36.0
cam_data.clip_start = 0.1
cam_data.clip_end = 1000.0
cam = bpy.data.objects.new("T41_R21B_LANE05_OVERVIEW_FINAL_TEMP", cam_data)
scene.collection.objects.link(cam)
cam.location = Vector((-1.5, -17.0, 10.0))
target = Vector((-3.8, -6.5, 2.3))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

scene.render.engine = "CYCLES"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.compression = 12
scene.render.film_transparent = False
scene.render.filepath = OUT

gpu_mode = "GPU"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    enabled = 0
    for dev in prefs.devices:
        dev.use = True
        if dev.type != "CPU":
            enabled += 1
    if enabled == 0:
        scene.cycles.device = "CPU"
        gpu_mode = "CPU_FALLBACK_NO_CUDA_DEVICE"
    else:
        scene.cycles.device = "GPU"
except Exception as exc:
    scene.cycles.device = "CPU"
    gpu_mode = "CPU_FALLBACK_" + str(exc)[:120]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
start = time.time()
bpy.ops.render.render(write_still=True)
elapsed = round(time.time() - start, 2)
result = {
    "batch": "T41_R21_PHASE12B_LANE05_OVERVIEW_FINAL",
    "prototype_model": MODEL,
    "prototype_model_sha256": model_hash,
    "prototype_model_modified": False,
    "saved_blend": False,
    "camera": {
        "location": [round(float(v),4) for v in cam.location],
        "target": [round(float(v),4) for v in target],
        "lens_mm": cam.data.lens
    },
    "render": {
        "path": OUT,
        "bytes": os.path.getsize(OUT),
        "sha256": sha256(OUT),
        "engine": "CYCLES",
        "resolution": [1920,1080],
        "samples": 48,
        "device": gpu_mode,
        "denoising": True,
        "elapsed_seconds": elapsed
    },
    "isolation": {"kept_objects":len(kept),"temporarily_hidden_objects":len(hidden)},
    "source_full_station_preserved": True,
    "all_10_lanes_preserved": True
}
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("R21_PHASE12B_OVERVIEW_FINAL_COMPLETE", json.dumps(result, ensure_ascii=False))
