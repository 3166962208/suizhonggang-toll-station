# T41 P04: non-destructive multiview geometry audit renders for the standalone robot.
# This script never saves the Blender file. It creates temporary camera/lights/floor in memory.
import bpy
import os
import sys
import json
import time
import hashlib
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend")
RENDER_DIR = Path("D:/software/blender/projects/renders/T41_robot_only")
REPORT_DIR = Path("D:/software/blender/projects/reports")
VIEWS = {
    "front": {
        "location": (3.8, 0.0, 1.35),
        "target": (0.0, 0.0, 1.16),
        "ortho_scale": 2.85,
    },
    "rear": {
        "location": (-3.8, 0.0, 1.35),
        "target": (0.0, 0.0, 1.16),
        "ortho_scale": 2.85,
    },
    "service": {
        "location": (0.0, 3.8, 1.35),
        "target": (0.0, 0.0, 1.16),
        "ortho_scale": 2.85,
    },
    "marking": {
        "location": (0.0, -3.8, 1.35),
        "target": (0.0, 0.0, 1.16),
        "ortho_scale": 2.85,
    },
    "three_quarter": {
        "location": (3.6, -2.8, 2.05),
        "target": (0.0, -0.02, 1.16),
        "ortho_scale": 3.15,
    },
    "top": {
        "location": (0.0, -0.05, 4.4),
        "target": (0.0, 0.0, 0.25),
        "ortho_scale": 1.75,
    },
}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def parse_args():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    view = args[0] if args else "front"
    samples = int(args[1]) if len(args) > 1 else 8
    resolution = int(args[2]) if len(args) > 2 else 512
    if view not in VIEWS:
        raise ValueError("Unknown view: " + view)
    return view, samples, resolution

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

if not MODEL.is_file():
    raise FileNotFoundError(str(MODEL))
if Path(bpy.data.filepath).resolve().as_posix().lower() != MODEL.resolve().as_posix().lower():
    raise RuntimeError("Unexpected input Blend: " + bpy.data.filepath)

asset_collection = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if asset_collection is None:
    raise RuntimeError("Standalone robot collection missing.")
robot_parts = [o for o in asset_collection.all_objects if o.type in {"MESH", "CURVE", "FONT"}]
if len(robot_parts) != 149:
    raise RuntimeError("Expected 149 robot parts; got " + str(len(robot_parts)))

view_name, samples, resolution = parse_args()
view = VIEWS[view_name]
RENDER_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.device = "GPU"

# Explicitly select CUDA only. OptiX is known to fail on this workstation's old driver.
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "CUDA"
prefs.get_devices()
cuda_devices = [d for d in prefs.devices if d.type == "CUDA"]
if not cuda_devices:
    raise RuntimeError("No CUDA device was enumerated by Cycles.")
for device in prefs.devices:
    device.use = (device.type == "CUDA")

temp_collection = bpy.data.collections.new("T41_P04_TEMP_RENDER_SETUP")
scene.collection.children.link(temp_collection)

# Neutral floor just below the cable loop's lowest point; this collection is never saved.
floor_mesh = bpy.data.meshes.new("T41_P04_TEMP_FLOOR_MESH")
floor_mesh.from_pydata(
    [(-12.0, -12.0, -0.008), (12.0, -12.0, -0.008),
     (12.0, 12.0, -0.008), (-12.0, 12.0, -0.008)],
    [], [(0, 1, 2, 3)]
)
floor_mesh.update()
floor = bpy.data.objects.new("T41_P04_TEMP_FLOOR", floor_mesh)
temp_collection.objects.link(floor)
floor_mat = bpy.data.materials.new("T41_P04_TEMP_FLOOR_MAT")
floor_mat.diffuse_color = (0.075, 0.082, 0.09, 1.0)
floor_mat.use_nodes = True
floor_bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
floor_bsdf.inputs["Base Color"].default_value = (0.075, 0.082, 0.09, 1.0)
floor_bsdf.inputs["Roughness"].default_value = 0.82
floor.data.materials.append(floor_mat)

# Neutral studio world.
if scene.world is None:
    scene.world = bpy.data.worlds.new("T41_P04_TEMP_WORLD")
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (0.22, 0.24, 0.27, 1.0)
background.inputs["Strength"].default_value = 0.32

target = view["target"]
add_area_light(temp_collection, "T41_P04_KEY", (3.4, -4.0, 4.6), target, 1350, 4.0, 3.0)
add_area_light(temp_collection, "T41_P04_FILL", (1.0, 4.2, 3.1), target, 750, 3.5, 3.0)
add_area_light(temp_collection, "T41_P04_RIM", (-3.2, -1.0, 4.0), target, 1050, 3.0, 2.5)
add_area_light(temp_collection, "T41_P04_TOP", (0.0, 0.0, 5.2), target, 500, 3.0)

camera_data = bpy.data.cameras.new("T41_P04_TEMP_CAMERA_DATA")
camera = bpy.data.objects.new("T41_P04_TEMP_CAMERA", camera_data)
temp_collection.objects.link(camera)
camera.location = view["location"]
aim(camera, target)
camera_data.type = "ORTHO"
camera_data.ortho_scale = view["ortho_scale"]
camera_data.lens = 55
scene.camera = camera

scene.render.resolution_x = resolution
scene.render.resolution_y = int(resolution * 4 / 3)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0
scene.render.filepath = str(RENDER_DIR / (view_name + "_r01.png"))

start = time.perf_counter()
result = bpy.ops.render.render(write_still=True)
elapsed = time.perf_counter() - start
output = Path(scene.render.filepath)
if "FINISHED" not in result or not output.is_file() or output.stat().st_size == 0:
    raise RuntimeError("Render did not produce a valid image: " + str(result))

report = {
    "status": "RENDERED",
    "view": view_name,
    "model": str(MODEL),
    "model_sha256": sha256_file(MODEL),
    "output": str(output),
    "output_bytes": output.stat().st_size,
    "output_sha256": sha256_file(output),
    "resolution": [scene.render.resolution_x, scene.render.resolution_y],
    "samples": samples,
    "engine": scene.render.engine,
    "device": scene.cycles.device,
    "compute_device_type": prefs.compute_device_type,
    "cuda_devices": [d.name for d in cuda_devices],
    "elapsed_seconds": round(elapsed, 3),
    "saved_blend": False,
}
report_path = REPORT_DIR / ("T41_P04_" + view_name + "_render_r01.json")
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("P04_RESULT_JSON=" + json.dumps(report, ensure_ascii=False))
print("P04_REPORT=" + str(report_path))
