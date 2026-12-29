# T41 P06-B: read-only close-up audit of front card / ETC / QR assemblies.
# The Blend is never saved; only temporary camera and lighting objects are created in memory.
import bpy
import json
import time
import hashlib
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend")
OUTPUT = Path("D:/software/blender/projects/renders/T41_robot_only_p06/card_etc_qr_closeup_r02.png")
REPORT = Path("D:/software/blender/projects/reports/T41_P06B_card_etc_qr_closeup_r02.json")
EXPECTED_MODEL_SHA256 = "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c"
SAMPLES = 32
RESOLUTION = (1024, 1280)
CAMERA_TARGET = (0.41, -0.12, 0.90)
CAMERA_LOCATION = (3.8, -0.12, 0.90)
ORTHO_SCALE = 1.25

TARGET_OBJECTS = (
    "T41_WHITE_01_upper_workstation_card_area",
    "T41_WHITE_01_upper_workstation_etc_area",
    "T41_WHITE_01_upper_workstation_qr_area",
    "T41_WHITE_01_upper_workstation_qr_code",
    "T41_R5_upper_card_recess_housing",
    "T41_R5_upper_card_dark_cavity",
    "T41_R5_upper_card_yellow_guide",
    "T41_R4_upper_etc_reader_housing",
    "T41_R4_upper_etc_display_bezel",
    "T41_R4_upper_etc_display_glass",
    "T41_R4_upper_etc_sensor_outer",
    "T41_R4_upper_etc_sensor_inner",
    "T41_R4_upper_etc_sensor_lens",
    "T41_R4_upper_qr_code_frame",
    "T41_R4_upper_card_instruction_strip",
    "T41_R4_upper_card_instruction_text",
    "T41_WHITE_01_lower_workstation_card_area",
    "T41_WHITE_01_lower_workstation_etc_area",
    "T41_WHITE_01_lower_workstation_qr_area",
    "T41_WHITE_01_lower_workstation_qr_code",
    "T41_R5_lower_card_recess_housing",
    "T41_R5_lower_card_dark_cavity",
    "T41_R5_lower_card_yellow_guide",
    "T41_R4_lower_etc_reader_housing",
    "T41_R4_lower_etc_display_bezel",
    "T41_R4_lower_etc_display_glass",
    "T41_R4_lower_etc_sensor_outer",
    "T41_R4_lower_etc_sensor_inner",
    "T41_R4_lower_etc_sensor_lens",
    "T41_R4_lower_qr_code_frame",
    "T41_R4_lower_card_instruction_strip",
    "T41_R4_lower_card_instruction_text",
)

def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def vec(values):
    return [round(float(v), 5) for v in values]

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def object_record(obj):
    corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    mins = [min(v[i] for v in corners) for i in range(3)]
    maxs = [max(v[i] for v in corners) for i in range(3)]
    return {
        "name": obj.name,
        "type": obj.type,
        "world_aabb_xyz_m": vec([maxs[i] - mins[i] for i in range(3)]),
        "bbox_min_world_m": vec(mins),
        "bbox_max_world_m": vec(maxs),
        "vertices": len(obj.data.vertices) if obj.type == "MESH" else None,
        "polygons": len(obj.data.polygons) if obj.type == "MESH" else None,
        "materials": sorted({slot.material.name for slot in obj.material_slots if slot.material})
    }

if not MODEL.is_file():
    raise FileNotFoundError(str(MODEL))
if Path(bpy.data.filepath).resolve() != MODEL.resolve():
    raise RuntimeError("Unexpected Blend loaded: " + bpy.data.filepath)
model_sha_before = sha256_file(MODEL)
if model_sha_before != EXPECTED_MODEL_SHA256:
    raise RuntimeError("R02 SHA-256 mismatch: " + model_sha_before)
if OUTPUT.exists():
    raise FileExistsError("Refusing to overwrite output: " + str(OUTPUT))
if REPORT.exists():
    raise FileExistsError("Refusing to overwrite report: " + str(REPORT))

asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if asset is None:
    raise RuntimeError("Standalone robot collection missing")
parts = [obj for obj in asset.all_objects if obj.type in {"MESH", "CURVE", "FONT"}]
if len(parts) != 149:
    raise RuntimeError("Expected 149 robot parts; found " + str(len(parts)))
missing = [name for name in TARGET_OBJECTS if bpy.data.objects.get(name) is None]
if missing:
    raise RuntimeError("Missing card/ETC/QR objects: " + repr(missing))

records = [object_record(bpy.data.objects[name]) for name in TARGET_OBJECTS]
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.device = "GPU"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "CUDA"
prefs.get_devices()
cuda_devices = [device for device in prefs.devices if device.type == "CUDA"]
if not cuda_devices:
    raise RuntimeError("No CUDA device was enumerated by Cycles")
for device in prefs.devices:
    device.use = (device.type == "CUDA")

temp = bpy.data.collections.new("T41_P06B_TEMP_RENDER_SETUP")
scene.collection.children.link(temp)
if scene.world is None:
    scene.world = bpy.data.worlds.new("T41_P06B_TEMP_WORLD")
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (0.22, 0.24, 0.27, 1.0)
background.inputs["Strength"].default_value = 0.28

def add_light(name, location, energy, size, size_y=None):
    data = bpy.data.lights.new(name=name, type="AREA")
    data.energy = energy
    data.shape = "RECTANGLE" if size_y else "DISK"
    data.size = size
    if size_y:
        data.size_y = size_y
    obj = bpy.data.objects.new(name, data)
    temp.objects.link(obj)
    obj.location = location
    aim(obj, CAMERA_TARGET)
    return obj

add_light("T41_P06B_KEY", (2.8, -2.6, 2.8), 850, 2.4, 1.8)
add_light("T41_P06B_FILL", (2.6, 2.6, 1.2), 550, 2.2, 1.8)
add_light("T41_P06B_RIM", (-1.0, -0.4, 2.2), 450, 2.0, 1.5)

camera_data = bpy.data.cameras.new("T41_P06B_FRONT_TEMP_CAMERA_DATA")
camera = bpy.data.objects.new("T41_P06B_FRONT_TEMP_CAMERA", camera_data)
temp.objects.link(camera)
camera.location = CAMERA_LOCATION
aim(camera, CAMERA_TARGET)
camera_data.type = "ORTHO"
camera_data.ortho_scale = ORTHO_SCALE
camera_data.lens = 55
scene.camera = camera

scene.render.resolution_x = RESOLUTION[0]
scene.render.resolution_y = RESOLUTION[1]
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
    raise RuntimeError("P06-B card/ETC/QR close-up render failed: " + str(result))

model_sha_after = sha256_file(MODEL)
if model_sha_after != model_sha_before:
    raise RuntimeError("R02 Blend changed during P06-B render")

report = {
    "status": "P06B_CARD_ETC_QR_CLOSEUP_RENDER_COMPLETE",
    "phase": "P06-B",
    "model": str(MODEL),
    "model_sha256_before": model_sha_before,
    "model_sha256_after": model_sha_after,
    "asset_parts": len(parts),
    "target_objects": records,
    "output": str(OUTPUT),
    "output_bytes": OUTPUT.stat().st_size,
    "output_sha256": sha256_file(OUTPUT),
    "resolution": list(RESOLUTION),
    "samples": SAMPLES,
    "engine": scene.render.engine,
    "device": scene.cycles.device,
    "compute_device_type": prefs.compute_device_type,
    "cuda_devices": [device.name for device in cuda_devices],
    "camera_location": list(CAMERA_LOCATION),
    "camera_target": list(CAMERA_TARGET),
    "ortho_scale": ORTHO_SCALE,
    "elapsed_seconds": round(elapsed, 3),
    "blend_saved": False,
    "geometry_modified": False,
    "materials_modified": False,
    "visual_review": "PENDING_PHOTO_10_COMPARISON",
    "user_acceptance": False
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("P06B_RESULT=" + json.dumps({
    "status": report["status"],
    "output": str(OUTPUT),
    "output_bytes": report["output_bytes"],
    "output_sha256": report["output_sha256"],
    "resolution": list(RESOLUTION),
    "samples": SAMPLES,
    "cuda_devices": report["cuda_devices"],
    "elapsed_seconds": report["elapsed_seconds"],
    "model_hash_unchanged": model_sha_after == model_sha_before,
    "report": str(REPORT)
}, ensure_ascii=False))
