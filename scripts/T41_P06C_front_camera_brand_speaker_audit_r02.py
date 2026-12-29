# T41 P06-C: read-only audit of the front camera, branding, speaker grilles and vent/chevron details.
# The Blend is never saved; temporary cameras and lights exist only in memory.
import bpy
import json
import time
import hashlib
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend")
OUTPUT_DIR = Path("D:/software/blender/projects/renders/T41_robot_only_p06")
REPORT = Path("D:/software/blender/projects/reports/T41_P06C_front_camera_brand_speaker_r02.json")
EXPECTED_MODEL_SHA256 = "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c"

VIEWS = {
    "front_brand_speaker_strip": {
        "location": (3.8, 0.20, 1.38), "target": (0.41, 0.20, 1.38),
        "ortho_scale": 1.80, "resolution": (768, 1024), "samples": 24
    },
    "front_camera_macro": {
        "location": (3.8, -0.013, 2.017), "target": (0.38, -0.013, 2.017),
        "ortho_scale": 0.19, "resolution": (768, 768), "samples": 32
    },
    "front_speaker_macro": {
        "location": (3.8, 0.309, 1.39), "target": (0.38, 0.309, 1.39),
        "ortho_scale": 0.24, "resolution": (768, 768), "samples": 32
    }
}

TARGET_OBJECTS = (
    "T41_R4_camera_lens_outer",
    "T41_R4_camera_lens_inner",
    "T41_R4_camera_lens_glass",
    "T41_R5_camera_trim",
    "T41_R3_front_brand_photo_decal",
    "T41_WHITE_01_front_brand_logo_1",
    "T41_WHITE_01_front_brand_logo_2",
    "T41_WHITE_01_front_brand_text",
    "T41_R16_front_speaker_grille_upper",
    "T41_R16_front_speaker_grille_lower",
    "T41_R3_front_chevrons_upper",
    "T41_R3_front_chevrons_lower",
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
if REPORT.exists():
    raise FileExistsError("Refusing to overwrite report: " + str(REPORT))
if OUTPUT_DIR.exists():
    for view_name in VIEWS:
        if (OUTPUT_DIR / (view_name + "_r02.png")).exists():
            raise FileExistsError("Refusing to overwrite existing output: " + view_name)

asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if asset is None:
    raise RuntimeError("Standalone robot collection missing")
parts = [obj for obj in asset.all_objects if obj.type in {"MESH", "CURVE", "FONT"}]
if len(parts) != 149:
    raise RuntimeError("Expected 149 robot parts; found " + str(len(parts)))
missing = [name for name in TARGET_OBJECTS if bpy.data.objects.get(name) is None]
if missing:
    raise RuntimeError("Missing front camera/brand/speaker objects: " + repr(missing))

records = [object_record(bpy.data.objects[name]) for name in TARGET_OBJECTS]
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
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

temp = bpy.data.collections.new("T41_P06C_TEMP_RENDER_SETUP")
scene.collection.children.link(temp)
if scene.world is None:
    scene.world = bpy.data.worlds.new("T41_P06C_TEMP_WORLD")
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
    aim(obj, (0.41, 0.15, 1.4))
    return obj

add_light("T41_P06C_KEY", (2.8, -2.6, 3.2), 900, 2.6, 2.0)
add_light("T41_P06C_FILL", (2.6, 2.8, 1.5), 600, 2.4, 2.0)
add_light("T41_P06C_RIM", (-1.0, 0.1, 2.8), 500, 2.2, 1.8)

render_records = []
start_all = time.perf_counter()
for view_name, view in VIEWS.items():
    camera_data = bpy.data.cameras.new("T41_P06C_" + view_name.upper() + "_CAMERA_DATA")
    camera = bpy.data.objects.new("T41_P06C_" + view_name.upper() + "_CAMERA", camera_data)
    temp.objects.link(camera)
    camera.location = view["location"]
    aim(camera, view["target"])
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = view["ortho_scale"]
    camera_data.lens = 55
    scene.camera = camera
    scene.render.resolution_x = view["resolution"][0]
    scene.render.resolution_y = view["resolution"][1]
    scene.render.resolution_percentage = 100
    scene.cycles.samples = view["samples"]
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    output = OUTPUT_DIR / (view_name + "_r02.png")
    scene.render.filepath = str(output)
    start = time.perf_counter()
    result = bpy.ops.render.render(write_still=True)
    elapsed = time.perf_counter() - start
    if "FINISHED" not in result or not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("Render failed for " + view_name + ": " + str(result))
    render_records.append({
        "view": view_name, "output": str(output),
        "bytes": output.stat().st_size, "sha256": sha256_file(output),
        "resolution": list(view["resolution"]), "samples": view["samples"],
        "elapsed_seconds": round(elapsed, 3)
    })
    print("P06C_RENDER=" + json.dumps(render_records[-1], ensure_ascii=False))

model_sha_after = sha256_file(MODEL)
if model_sha_after != model_sha_before:
    raise RuntimeError("R02 Blend changed during P06-C render")

report = {
    "status": "P06C_FRONT_CAMERA_BRAND_SPEAKER_RENDER_COMPLETE",
    "phase": "P06-C",
    "model": str(MODEL),
    "model_sha256_before": model_sha_before,
    "model_sha256_after": model_sha_after,
    "asset_parts": len(parts),
    "target_objects": records,
    "renders": render_records,
    "engine": scene.render.engine,
    "device": scene.cycles.device,
    "compute_device_type": prefs.compute_device_type,
    "cuda_devices": [device.name for device in cuda_devices],
    "total_elapsed_seconds": round(time.perf_counter() - start_all, 3),
    "blend_saved": False,
    "geometry_modified": False,
    "materials_modified": False,
    "visual_review": "PENDING_PHOTO_10_COMPARISON",
    "user_acceptance": False
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("P06C_RESULT=" + json.dumps({
    "status": report["status"],
    "render_count": len(render_records),
    "renders": render_records,
    "total_elapsed_seconds": report["total_elapsed_seconds"],
    "model_hash_unchanged": model_sha_after == model_sha_before,
    "report": str(REPORT)
}, ensure_ascii=False))
