# T41 R21 Phase 11: R21b clear-glass interaction prototype.
# Creates a new copy; never overwrites R18 or R21.
import bpy, os, json, hashlib, time
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
SOURCE = os.path.join(ROOT, "models", "T41_lane05_prototype_r21.blend")
MODEL_OUT = os.path.join(ROOT, "models", "T41_lane05_prototype_r21b.blend")
RENDER_OUT = os.path.join(ROOT, "renders", "T41_R21", "09_lane05_driver_eye_clear_glass.png")
REPORT_OUT = os.path.join(ROOT, "reports", "T41_R21_phase11_r21b_glass_test.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def set_input(node, names, value):
    if isinstance(names, str):
        names = [names]
    for name in names:
        socket = node.inputs.get(name)
        if socket is not None:
            socket.default_value = value
            return name
    return None

bpy.ops.wm.open_mainfile(filepath=SOURCE)
source_hash = sha256(SOURCE)
scene = bpy.context.scene

glass = bpy.data.materials.get("R21_LANE05_VEHICLE_windows")
if glass is None:
    raise RuntimeError("Target-only vehicle glass material not found")
principled = next((n for n in glass.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
if principled is None:
    raise RuntimeError("Principled BSDF not found on target vehicle glass")
set_input(principled, "Base Color", (0.58, 0.72, 0.78, 1.0))
set_input(principled, "Roughness", 0.022)
set_input(principled, "IOR", 1.46)
set_input(principled, ["Transmission Weight", "Transmission"], 0.98)
set_input(principled, "Coat Weight", 0.08)
set_input(principled, "Coat Roughness", 0.025)

# Permanent driver-eye camera in R21b.
cam_data = bpy.data.cameras.new("T41_R21B_LANE05_DRIVER_EYE_CAMERA")
cam_data.lens = 20.0
cam_data.sensor_width = 36.0
cam_data.clip_start = 0.03
cam_data.clip_end = 1000.0
cam = bpy.data.objects.new("T41_R21B_LANE05_DRIVER_EYE_CAMERA", cam_data)
scene.collection.objects.link(cam)
cam.location = Vector((-3.1, -7.7, 1.45))
target = Vector((-4.63, -7.25, 1.55))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

# Store final-quality render defaults in the R21b Blend.
scene.render.engine = "CYCLES"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.device = "GPU"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.25

os.makedirs(os.path.dirname(MODEL_OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=MODEL_OUT)
model_hash = sha256(MODEL_OUT)
model_bytes = os.path.getsize(MODEL_OUT)

# Temporarily isolate the target lane and remove the vehicle shell from the
# driver's eye view, retaining window glass/frame/mirror.
robot_collection = bpy.data.collections.get("T41_WHITE_TERMINAL")
rig_collection = bpy.data.collections.get("T41_R11_RENDER_RIG")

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

kept, hidden, vehicle_shell_hidden = [], [], []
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

scene.render.resolution_x = 1200
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.cycles.samples = 24
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.compression = 18
scene.render.filepath = RENDER_OUT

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

os.makedirs(os.path.dirname(RENDER_OUT), exist_ok=True)
start = time.time()
bpy.ops.render.render(write_still=True)
elapsed = round(time.time() - start, 2)
report = {
    "batch": "T41_R21_PHASE11_R21B_CLEAR_GLASS",
    "source_model": SOURCE,
    "source_model_sha256": source_hash,
    "source_model_modified": False,
    "prototype_model": MODEL_OUT,
    "prototype_model_bytes": model_bytes,
    "prototype_model_sha256": model_hash,
    "scene_objects": len(scene.objects),
    "window_material": {
        "name": glass.name,
        "users": glass.users,
        "base_color": [0.58,0.72,0.78,1.0],
        "roughness": 0.022,
        "ior": 1.46,
        "transmission_weight": 0.98,
        "coat_weight": 0.08
    },
    "camera": {
        "name": cam.name,
        "location": [round(float(v),4) for v in cam.location],
        "target": [round(float(v),4) for v in target],
        "lens_mm": cam.data.lens
    },
    "vehicle_shell_hidden_for_preview": vehicle_shell_hidden,
    "render": {
        "path": RENDER_OUT,
        "bytes": os.path.getsize(RENDER_OUT),
        "sha256": sha256(RENDER_OUT),
        "engine": "CYCLES",
        "resolution": [1200,900],
        "samples": 24,
        "device": gpu_mode,
        "denoising": True,
        "elapsed_seconds": elapsed,
        "kept_objects": len(kept),
        "temporarily_hidden_objects": len(hidden)
    },
    "saved_blend_contains_full_station": True,
    "saved_blend_contains_all_lanes": True,
    "source_model_saved_over": False
}
os.makedirs(os.path.dirname(REPORT_OUT), exist_ok=True)
with open(REPORT_OUT, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print("R21_PHASE11_R21B_GLASS_COMPLETE", json.dumps(report, ensure_ascii=False))
