# T41 R21 Phase 7: build an R21 lane_05 prototype copy with target-only
# vehicle/booth PBR material variants and prototype lighting. R18 is never overwritten.
import bpy, os, json, hashlib, time
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
SOURCE = os.path.join(ROOT, "models", "T41_white_terminal_detail_r18.blend")
MODEL_OUT = os.path.join(ROOT, "models", "T41_lane05_prototype_r21.blend")
RENDER_OUT = os.path.join(ROOT, "renders", "T41_R21", "05_lane05_material_test.png")
REPORT_OUT = os.path.join(ROOT, "reports", "T41_R21_phase7_material_test.json")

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
            try:
                socket.default_value = value
                return name
            except Exception:
                pass
    return None

def principled(mat):
    if not mat.use_nodes:
        mat.use_nodes = True
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)

def tune_material(mat, group, original_name):
    node = principled(mat)
    if node is None:
        return
    if group == "vehicle":
        if original_name in {"body", "roof"}:
            set_input(node, "Metallic", 0.38 if original_name == "body" else 0.32)
            set_input(node, "Roughness", 0.21)
            set_input(node, "Coat Weight", 0.52)
            set_input(node, "Coat Roughness", 0.11)
            set_input(node, "IOR", 1.5)
        elif original_name == "windows":
            set_input(node, "Base Color", (0.025, 0.065, 0.085, 1.0))
            set_input(node, "Metallic", 0.0)
            set_input(node, "Roughness", 0.055)
            set_input(node, "IOR", 1.46)
            set_input(node, ["Transmission Weight", "Transmission"], 0.9)
            set_input(node, "Coat Weight", 0.22)
            set_input(node, "Coat Roughness", 0.035)
        elif original_name in {"rim", "spoke", "grille", "mirror"}:
            set_input(node, "Metallic", 0.78 if original_name != "mirror" else 0.72)
            set_input(node, "Roughness", 0.24 if original_name != "mirror" else 0.18)
            set_input(node, "Coat Weight", 0.12)
        elif original_name == "tire":
            set_input(node, "Base Color", (0.018, 0.02, 0.022, 1.0))
            set_input(node, "Metallic", 0.0)
            set_input(node, "Roughness", 0.94)
        elif original_name == "headlight":
            set_input(node, "Base Color", (0.72, 0.84, 0.95, 1.0))
            set_input(node, "Roughness", 0.07)
            set_input(node, "IOR", 1.46)
            set_input(node, ["Transmission Weight", "Transmission"], 0.55)
            set_input(node, "Coat Weight", 0.25)
        elif original_name == "tail_light":
            set_input(node, "Base Color", (0.52, 0.018, 0.028, 1.0))
            set_input(node, "Roughness", 0.16)
            set_input(node, "Coat Weight", 0.35)
            set_input(node, "Emission Color", (0.28, 0.004, 0.006, 1.0))
            set_input(node, "Emission Strength", 0.12)
        elif original_name == "window_pillar":
            set_input(node, "Base Color", (0.018, 0.022, 0.026, 1.0))
            set_input(node, "Roughness", 0.32)
            set_input(node, "Metallic", 0.12)
        elif original_name == "license_plate":
            set_input(node, "Roughness", 0.42)
    elif group == "booth":
        if original_name == "booth_window":
            set_input(node, "Base Color", (0.055, 0.12, 0.16, 1.0))
            set_input(node, "Metallic", 0.0)
            set_input(node, "Roughness", 0.07)
            set_input(node, "IOR", 1.46)
            set_input(node, ["Transmission Weight", "Transmission"], 0.86)
            set_input(node, "Coat Weight", 0.22)
            set_input(node, "Coat Roughness", 0.04)
        elif original_name == "booth_shell":
            set_input(node, "Metallic", 0.12)
            set_input(node, "Roughness", 0.36)
            set_input(node, "Coat Weight", 0.24)
            set_input(node, "Coat Roughness", 0.18)
        elif original_name == "booth_roof":
            set_input(node, "Metallic", 0.58)
            set_input(node, "Roughness", 0.27)
            set_input(node, "Coat Weight", 0.14)
        elif original_name in {"window_mullion", "window_sill"}:
            set_input(node, "Metallic", 0.62 if original_name == "window_mullion" else 0.5)
            set_input(node, "Roughness", 0.28)
            set_input(node, "Coat Weight", 0.14)
        elif original_name in {"aircon", "aircon_grille"}:
            set_input(node, "Metallic", 0.48)
            set_input(node, "Roughness", 0.34)
        elif original_name == "door_panel":
            set_input(node, "Metallic", 0.16)
            set_input(node, "Roughness", 0.34)
            set_input(node, "Coat Weight", 0.18)
        elif original_name == "bollard":
            set_input(node, "Roughness", 0.38)
            set_input(node, "Coat Weight", 0.18)
        elif original_name == "bollard_stripe":
            set_input(node, "Roughness", 0.42)
        elif original_name == "signpost":
            set_input(node, "Metallic", 0.5)
            set_input(node, "Roughness", 0.3)

def localize_group_materials(objects, group):
    cache = {}
    changed = []
    for obj in objects:
        if not obj.material_slots:
            continue
        for slot_index, slot in enumerate(obj.material_slots):
            original = slot.material
            if original is None:
                continue
            key = original.name
            if key not in cache:
                copy = original.copy()
                copy.name = "R21_LANE05_" + group.upper() + "_" + key
                tune_material(copy, group, key)
                cache[key] = copy
            slot.link = "OBJECT"
            slot.material = cache[key]
            changed.append({"object": obj.name, "original": key, "copy": cache[key].name})
    return cache, changed

bpy.ops.wm.open_mainfile(filepath=SOURCE)
source_hash = sha256(SOURCE)
scene = bpy.context.scene
all_objects_before = len(scene.objects)

vehicle_objects = [o for o in scene.objects if o.name.lower().startswith("vehicle_01__")]
booth_objects = [o for o in scene.objects if o.name.lower().startswith(("island_04__", "island_05__"))]
vehicle_cache, vehicle_assignments = localize_group_materials(vehicle_objects, "vehicle")
booth_cache, booth_assignments = localize_group_materials(booth_objects, "booth")

# Prototype lighting: balanced daylight with restrained warm key/cool fill.
for obj in scene.objects:
    if obj.type != "LIGHT":
        continue
    d = obj.data
    if obj.name == "T41_R11_SUN_DAYLIGHT":
        d.energy = 1.35
        d.angle = 0.12
    elif obj.name == "T41_R11_KEY_SOFTBOX":
        d.energy = 900.0
        d.size = 14.0
        d.color = (1.0, 0.96, 0.9)
    elif obj.name == "T41_R11_FILL_SOFTBOX":
        d.energy = 430.0
        d.size = 18.0
        d.color = (0.84, 0.91, 1.0)
    elif obj.name == "T41_R11_RIM_SOFTBOX":
        d.energy = 650.0
        d.size = 12.0
        d.color = (1.0, 0.92, 0.82)
    elif obj.name == "T41_R11_LANE_SOFTBOX":
        d.energy = 360.0
        d.size = 9.0
        d.color = (1.0, 1.0, 1.0)
    elif obj.name == "Light":
        d.energy = 280.0

if scene.world and scene.world.use_nodes:
    for node in scene.world.node_tree.nodes:
        if node.type == "BACKGROUND":
            node.inputs["Strength"].default_value = 0.24

scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.25
scene.render.engine = "CYCLES"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.device = "GPU"

# Permanent overview camera stored in the R21 prototype.
cam_data = bpy.data.cameras.new("T41_R21_LANE05_CAMERA_OVERVIEW")
cam_data.lens = 35.0
cam_data.sensor_width = 36.0
cam_data.clip_start = 0.1
cam_data.clip_end = 1000.0
cam = bpy.data.objects.new("T41_R21_LANE05_CAMERA_OVERVIEW", cam_data)
scene.collection.objects.link(cam)
cam.location = Vector((-0.5, -16.0, 12.0))
target = Vector((-4.1, -7.2, 2.1))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

# Save the full, unisolated prototype first: all 10 lanes and all station objects remain.
os.makedirs(os.path.dirname(MODEL_OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=MODEL_OUT)
model_hash = sha256(MODEL_OUT)
model_bytes = os.path.getsize(MODEL_OUT)

# Temporary target-lane render isolation only. These visibility flags are not saved.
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

# Low-cost preview overrides after the prototype has been saved at final settings.
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.cycles.samples = 8
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.compression = 18
scene.render.film_transparent = False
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
render_hash = sha256(RENDER_OUT)
report = {
    "batch": "T41_R21_PHASE7_TARGET_MATERIAL_UPDATE",
    "source_model": SOURCE,
    "source_model_sha256": source_hash,
    "source_model_modified": False,
    "prototype_model": MODEL_OUT,
    "prototype_model_bytes": model_bytes,
    "prototype_model_sha256": model_hash,
    "scene_objects": len(scene.objects),
    "scene_objects_before": all_objects_before,
    "vehicle_01_object_count": len(vehicle_objects),
    "island_04_05_object_count": len(booth_objects),
    "vehicle_material_copy_count": len(vehicle_cache),
    "booth_material_copy_count": len(booth_cache),
    "vehicle_assignments": vehicle_assignments,
    "booth_assignments": booth_assignments,
    "robot_materials_modified": False,
    "other_lane_materials_modified": False,
    "shared_road_canopy_materials_modified": False,
    "lighting": {
        "world_background_strength": 0.24,
        "sun_energy": 1.35,
        "key_energy": 900,
        "fill_energy": 430,
        "rim_energy": 650,
        "lane_energy": 360,
        "point_energy": 280,
        "exposure": -0.25
    },
    "camera": {
        "name": cam.name,
        "location": [round(float(v),4) for v in cam.location],
        "target": [round(float(v),4) for v in target],
        "lens_mm": cam.data.lens
    },
    "render": {
        "path": RENDER_OUT,
        "bytes": os.path.getsize(RENDER_OUT),
        "sha256": render_hash,
        "engine": "CYCLES",
        "resolution": [1280,720],
        "samples": 8,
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
print("R21_PHASE7_MATERIAL_TEST_COMPLETE", json.dumps(report, ensure_ascii=False))
