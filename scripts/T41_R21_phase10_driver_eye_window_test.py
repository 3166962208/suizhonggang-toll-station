# T41 R21 Phase 10: driver-eye POV through the updated vehicle_01 glass.
# The vehicle shell is temporarily hidden only for this diagnostic render.
import bpy, os, json, hashlib, time
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_lane05_prototype_r21.blend")
OUT = os.path.join(ROOT, "renders", "T41_R21", "08_lane05_driver_eye_window_test.png")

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
                b["max"][1] < -18.0 or b["min"][1] > 4.0)

bpy.ops.wm.open_mainfile(filepath=MODEL)
model_hash = sha256(MODEL)
scene = bpy.context.scene
robot_collection = bpy.data.collections.get("T41_WHITE_TERMINAL")
rig_collection = bpy.data.collections.get("T41_R11_RENDER_RIG")

kept, hidden = [], []
vehicle_shell_hidden = []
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
    keep_context = in_robot or in_rig or is_lane or is_island or is_vehicle or is_road or is_local_overhead
    if is_vehicle:
        keep_vehicle_part = any(token in n for token in ("__windows__", "__window_pillar__", "__mirror__"))
        obj.hide_render = not keep_vehicle_part
        if not keep_vehicle_part:
            vehicle_shell_hidden.append(obj.name)
    else:
        obj.hide_render = not keep_context
    (kept if not obj.hide_render else hidden).append(obj.name)

cam_data = bpy.data.cameras.new("T41_R21_LANE05_DRIVER_EYE_WINDOW_TEMP")
cam_data.lens = 20.0
cam_data.sensor_width = 36.0
cam_data.clip_start = 0.03
cam_data.clip_end = 1000.0
cam = bpy.data.objects.new("T41_R21_LANE05_DRIVER_EYE_WINDOW_TEMP", cam_data)
scene.collection.objects.link(cam)
cam.location = Vector((-3.25, -7.2, 1.45))
target = Vector((-4.63, -7.25, 1.55))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

scene.render.engine = "CYCLES"
scene.render.resolution_x = 1024
scene.render.resolution_y = 768
scene.render.resolution_percentage = 100
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.compression = 18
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
    "batch": "T41_R21_PHASE10_DRIVER_EYE_WINDOW_TEST",
    "prototype_model": MODEL,
    "prototype_model_sha256": model_hash,
    "prototype_model_modified": False,
    "saved_blend": False,
    "camera": {
        "location": [round(float(v),4) for v in cam.location],
        "target": [round(float(v),4) for v in target],
        "lens_mm": cam.data.lens
    },
    "vehicle_shell_temporarily_hidden": vehicle_shell_hidden,
    "kept_objects": len(kept),
    "temporarily_hidden_objects": len(hidden),
    "render": {
        "engine": "CYCLES",
        "resolution": [1024,768],
        "samples": 8,
        "device": gpu_mode,
        "denoising": True,
        "elapsed_seconds": elapsed,
        "path": OUT,
        "bytes": os.path.getsize(OUT),
        "sha256": sha256(OUT)
    }
}
print("R21_PHASE10_DRIVER_EYE_WINDOW_COMPLETE", json.dumps(result, ensure_ascii=False))
