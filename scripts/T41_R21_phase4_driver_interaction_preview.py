# T41 R21 Phase 4: driver-side interaction close-up camera preview.
# Camera-only, temporary visibility/settings; source Blend is never saved.
import bpy, os, json, hashlib, time
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_white_terminal_detail_r18.blend")
OUT = os.path.join(ROOT, "renders", "T41_R21", "03_lane05_driver_interaction_preview.png")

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
    return {
        "min": [min(v[i] for v in corners) for i in range(3)],
        "max": [max(v[i] for v in corners) for i in range(3)]
    }

def intersects_region(b):
    if not b:
        return False
    return not (
        b["max"][0] < -8.0 or b["min"][0] > 1.5 or
        b["max"][1] < -18.0 or b["min"][1] > 4.0
    )

bpy.ops.wm.open_mainfile(filepath=MODEL)
source_hash = sha256(MODEL)
scene = bpy.context.scene
robot_collection = bpy.data.collections.get("T41_WHITE_TERMINAL")
rig_collection = bpy.data.collections.get("T41_R11_RENDER_RIG")

kept = []
hidden = []
for obj in scene.objects:
    n = obj.name.lower()
    in_robot = bool(robot_collection and robot_collection in obj.users_collection)
    in_rig = bool(rig_collection and rig_collection in obj.users_collection)
    is_target_lane = n.startswith("lane_05__")
    is_target_island = n.startswith("island_04__") or n.startswith("island_05__")
    is_target_vehicle = n.startswith("vehicle_01__")
    is_road = n.startswith("road__")
    b = bounds(obj)
    is_local_overhead = bool(
        b and intersects_region(b) and b["max"][2] > 3.1 and
        not is_target_lane and not is_target_island and not in_robot and not in_rig
    )
    keep = in_robot or in_rig or is_target_lane or is_target_island or is_target_vehicle or is_road or is_local_overhead
    obj.hide_render = not keep
    (kept if keep else hidden).append(obj.name)

cam_data = bpy.data.cameras.new("T41_R21_LANE05_DRIVER_CAMERA_TEMP")
cam_data.lens = 50.0
cam_data.sensor_width = 36.0
cam_data.clip_start = 0.1
cam_data.clip_end = 1000.0
cam = bpy.data.objects.new("T41_R21_LANE05_DRIVER_CAMERA_TEMP", cam_data)
scene.collection.objects.link(cam)
cam.location = Vector((-2.2, -10.5, 4.5))
target = Vector((-4.5, -7.25, 1.5))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

scene.render.engine = "CYCLES"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.compression = 18
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.55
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
if not os.path.isfile(OUT):
    raise RuntimeError("Driver interaction preview output missing: " + OUT)

result = {
    "batch": "T41_R21_PHASE4_DRIVER_INTERACTION_PREVIEW",
    "source_model_sha256": source_hash,
    "source_model_modified": False,
    "saved_blend": False,
    "camera": {
        "name": cam.name,
        "location": [round(float(v), 4) for v in cam.location],
        "target": [round(float(v), 4) for v in target],
        "lens_mm": cam.data.lens
    },
    "render": {
        "engine": scene.render.engine,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "samples": scene.cycles.samples,
        "device": gpu_mode,
        "denoising": scene.cycles.use_denoising,
        "elapsed_seconds": elapsed
    },
    "isolation": {"kept_object_count": len(kept), "hidden_object_count": len(hidden)},
    "output": OUT,
    "output_bytes": os.path.getsize(OUT),
    "output_sha256": sha256(OUT)
}
print("R21_PHASE4_DRIVER_PREVIEW_COMPLETE", json.dumps(result, ensure_ascii=False))
