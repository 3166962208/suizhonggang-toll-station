# T41 P04: non-destructive bottom inspection render for the standalone robot.
# The script creates temporary camera/lights only; it never saves or edits the Blend.
import bpy
import json
import time
import hashlib
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend")
OUTPUT = Path("D:/software/blender/projects/renders/T41_robot_only/bottom_audit_r01.png")
REPORT = Path("D:/software/blender/projects/reports/T41_P04_bottom_audit_r01.json")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def add_light(collection, name, location, target, energy, size):
    data = bpy.data.lights.new(name=name, type="AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj

if not MODEL.is_file():
    raise FileNotFoundError(str(MODEL))
if Path(bpy.data.filepath).resolve().as_posix().lower() != MODEL.resolve().as_posix().lower():
    raise RuntimeError("Unexpected input Blend: " + bpy.data.filepath)
if OUTPUT.exists():
    raise FileExistsError("Refusing to overwrite existing render: " + str(OUTPUT))
if REPORT.exists():
    raise FileExistsError("Refusing to overwrite existing report: " + str(REPORT))

asset_collection = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if asset_collection is None:
    raise RuntimeError("Standalone robot collection missing.")
robot_parts = [o for o in asset_collection.all_objects if o.type in {"MESH", "CURVE", "FONT"}]
if len(robot_parts) != 149:
    raise RuntimeError("Expected 149 robot parts; got " + str(len(robot_parts)))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.device = "GPU"

prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "CUDA"
prefs.get_devices()
cuda_devices = [d for d in prefs.devices if d.type == "CUDA"]
if not cuda_devices:
    raise RuntimeError("No CUDA device was enumerated by Cycles.")
for device in prefs.devices:
    device.use = (device.type == "CUDA")

temp = bpy.data.collections.new("T41_P04_BOTTOM_TEMP_SETUP")
scene.collection.children.link(temp)

# No floor is added: the camera must see the underside and the real cable loop.
if scene.world is None:
    scene.world = bpy.data.worlds.new("T41_P04_BOTTOM_TEMP_WORLD")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.22, 0.24, 0.27, 1.0)
bg.inputs["Strength"].default_value = 0.32

target = (0.0, -0.15, 0.05)
add_light(temp, "T41_P04_BOTTOM_KEY", (2.2, -2.2, -1.4), target, 1100, 2.2)
add_light(temp, "T41_P04_BOTTOM_FILL", (-2.2, -1.0, -1.2), target, 850, 2.5)
add_light(temp, "T41_P04_BOTTOM_RIM", (0.0, 2.0, -1.4), target, 700, 2.0)

camera_data = bpy.data.cameras.new("T41_P04_BOTTOM_TEMP_CAMERA_DATA")
camera = bpy.data.objects.new("T41_P04_BOTTOM_TEMP_CAMERA", camera_data)
temp.objects.link(camera)
camera.location = (0.0, -0.15, -3.8)
aim(camera, target)
camera_data.type = "ORTHO"
camera_data.ortho_scale = 1.7
scene.camera = camera

scene.render.resolution_x = 768
scene.render.resolution_y = 1024
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0
scene.render.filepath = str(OUTPUT)

start = time.perf_counter()
result = bpy.ops.render.render(write_still=True)
elapsed = time.perf_counter() - start
if "FINISHED" not in result or not OUTPUT.is_file() or OUTPUT.stat().st_size == 0:
    raise RuntimeError("Bottom render did not produce a valid image: " + str(result))

report = {
    "status": "RENDERED",
    "phase": "P04",
    "view": "bottom",
    "model": str(MODEL),
    "model_sha256": sha256_file(MODEL),
    "output": str(OUTPUT),
    "output_bytes": OUTPUT.stat().st_size,
    "output_sha256": sha256_file(OUTPUT),
    "resolution": [scene.render.resolution_x, scene.render.resolution_y],
    "samples": scene.cycles.samples,
    "engine": scene.render.engine,
    "device": scene.cycles.device,
    "compute_device_type": prefs.compute_device_type,
    "cuda_devices": [d.name for d in cuda_devices],
    "elapsed_seconds": round(elapsed, 3),
    "saved_blend": False,
    "floor_added": False
}
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("P04_BOTTOM_RESULT=" + json.dumps(report, ensure_ascii=False))
