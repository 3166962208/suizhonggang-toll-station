# T41 R02 marking-side reflector close-up render.
# Read-only with respect to the Blend: temporary camera/lights/floor are not saved.
import bpy
import json
import hashlib
import time
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend")
RENDER_DIR = Path("D:/software/blender/projects/renders/T41_robot_only_r02")
REPORT_DIR = Path("D:/software/blender/projects/reports")
EXPECTED_MODEL_SHA256 = "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c"
TARGET_OBJECT = "T41_R5_marking_red_reflector"
OUTPUT_NAME = "marking_reflector_closeup_r02.png"
SAMPLES = 32
RES_X = 1024
RES_Y = 1280
CAMERA_TARGET = (0.10, -0.474, 0.80)
CAMERA_LOCATION = (0.10, -3.80, 0.80)
ORTHO_SCALE = 1.50

def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def aim(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

def add_area_light(collection, name, location, target, energy, size, size_y=None):
    data = bpy.data.lights.new(name=name, type="AREA")
    data.energy = energy
    data.shape = "RECTANGLE" if size_y else "DISK"
    data.size = size
    if size_y:
        data.size_y = size_y
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj

def bounds(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mins = [min(p[i] for p in pts) for i in range(3)]
    maxs = [max(p[i] for p in pts) for i in range(3)]
    return mins, maxs

if not MODEL.is_file():
    raise FileNotFoundError(str(MODEL))
if Path(bpy.data.filepath).resolve() != MODEL.resolve():
    raise RuntimeError("Unexpected input Blend: " + bpy.data.filepath)
model_sha = sha256_file(MODEL)
if model_sha != EXPECTED_MODEL_SHA256:
    raise RuntimeError("R02 SHA-256 mismatch: " + model_sha)

asset_collection = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if asset_collection is None:
    raise RuntimeError("Standalone robot collection missing")
parts = [o for o in asset_collection.all_objects if o.type in {"MESH", "CURVE", "FONT"}]
if len(parts) != 149:
    raise RuntimeError("Expected 149 robot parts, found " + str(len(parts)))
target_obj = bpy.data.objects.get(TARGET_OBJECT)
if target_obj is None or target_obj.type != "MESH":
    raise RuntimeError("Reflector mesh missing")
target_min, target_max = bounds(target_obj)
target_length = target_max[2] - target_min[2]
target_center = (target_max[2] + target_min[2]) / 2.0
if abs(target_length - 0.55) > 0.0001 or abs(target_center - 0.70) > 0.0001:
    raise RuntimeError("R02 reflector geometry not at verified dimensions")

RENDER_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
output = RENDER_DIR / OUTPUT_NAME
if output.exists():
    raise FileExistsError("Refusing to overwrite existing render: " + str(output))

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.device = "GPU"

# Explicit CUDA selection; the workstation's old driver cannot initialize OptiX.
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "CUDA"
prefs.get_devices()
cuda_devices = [d for d in prefs.devices if d.type == "CUDA"]
if not cuda_devices:
    raise RuntimeError("No CUDA device was enumerated by Cycles.")
for device in prefs.devices:
    device.use = (device.type == "CUDA")

temp_collection = bpy.data.collections.new("T41_R02_CLOSEUP_TEMP_SETUP")
scene.collection.children.link(temp_collection)

# Temporary neutral floor and world; neither is written back to the Blend.
floor_mesh = bpy.data.meshes.new("T41_R02_CLOSEUP_TEMP_FLOOR_MESH")
floor_mesh.from_pydata(
    [(-12.0, -12.0, -0.008), (12.0, -12.0, -0.008),
     (12.0, 12.0, -0.008), (-12.0, 12.0, -0.008)],
    [], [(0, 1, 2, 3)]
)
floor_mesh.update()
floor = bpy.data.objects.new("T41_R02_CLOSEUP_TEMP_FLOOR", floor_mesh)
temp_collection.objects.link(floor)
floor_mat = bpy.data.materials.new("T41_R02_CLOSEUP_TEMP_FLOOR_MAT")
floor_mat.diffuse_color = (0.075, 0.082, 0.09, 1.0)
floor_mat.use_nodes = True
floor_bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
floor_bsdf.inputs["Base Color"].default_value = (0.075, 0.082, 0.09, 1.0)
floor_bsdf.inputs["Roughness"].default_value = 0.82
floor.data.materials.append(floor_mat)

if scene.world is None:
    scene.world = bpy.data.worlds.new("T41_R02_CLOSEUP_TEMP_WORLD")
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (0.22, 0.24, 0.27, 1.0)
background.inputs["Strength"].default_value = 0.32

add_area_light(temp_collection, "T41_R02_CLOSEUP_KEY", (2.8, -3.2, 2.6), CAMERA_TARGET, 1100, 3.0, 2.0)
add_area_light(temp_collection, "T41_R02_CLOSEUP_FILL", (-2.4, -3.0, 1.4), CAMERA_TARGET, 650, 2.8, 2.2)
add_area_light(temp_collection, "T41_R02_CLOSEUP_RIM", (0.0, 1.8, 2.5), CAMERA_TARGET, 850, 2.5, 2.0)
add_area_light(temp_collection, "T41_R02_CLOSEUP_TOP", (0.0, -0.4, 3.4), CAMERA_TARGET, 350, 2.2)

camera_data = bpy.data.cameras.new("T41_R02_CLOSEUP_TEMP_CAMERA_DATA")
camera = bpy.data.objects.new("T41_R02_CLOSEUP_TEMP_CAMERA", camera_data)
temp_collection.objects.link(camera)
camera.location = CAMERA_LOCATION
aim(camera, CAMERA_TARGET)
camera_data.type = "ORTHO"
camera_data.ortho_scale = ORTHO_SCALE
camera_data.lens = 55
scene.camera = camera

scene.render.resolution_x = RES_X
scene.render.resolution_y = RES_Y
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0
scene.render.filepath = str(output)

start = time.perf_counter()
result = bpy.ops.render.render(write_still=True)
elapsed = time.perf_counter() - start
if "FINISHED" not in result or not output.is_file() or output.stat().st_size == 0:
    raise RuntimeError("Close-up render failed: " + str(result))

report = {
    "status": "R02_MARKING_CLOSEUP_RENDERED",
    "model": str(MODEL),
    "model_sha256": model_sha,
    "output": str(output),
    "output_bytes": output.stat().st_size,
    "output_sha256": sha256_file(output),
    "resolution": [RES_X, RES_Y],
    "samples": SAMPLES,
    "engine": scene.render.engine,
    "device": scene.cycles.device,
    "compute_device_type": prefs.compute_device_type,
    "cuda_devices": [d.name for d in cuda_devices],
    "target_object": TARGET_OBJECT,
    "target_dimensions_world_m": [round(float(v), 6) for v in target_obj.dimensions],
    "target_world_z_bounds_m": [round(float(target_min[2]), 6), round(float(target_max[2]), 6)],
    "target_center_z_m": round(float(target_center), 6),
    "camera_location": list(CAMERA_LOCATION),
    "camera_target": list(CAMERA_TARGET),
    "ortho_scale": ORTHO_SCALE,
    "elapsed_seconds": round(elapsed, 3),
    "saved_blend": False
}
report_path = REPORT_DIR / "T41_R02_marking_reflector_closeup_render.json"
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("R02_CLOSEUP_RESULT=" + json.dumps({
    "status": report["status"],
    "output": str(output),
    "output_bytes": report["output_bytes"],
    "output_sha256": report["output_sha256"],
    "resolution": report["resolution"],
    "samples": report["samples"],
    "cuda_devices": report["cuda_devices"],
    "elapsed_seconds": report["elapsed_seconds"],
    "report": str(report_path),
    "saved_blend": False
}, ensure_ascii=False))
