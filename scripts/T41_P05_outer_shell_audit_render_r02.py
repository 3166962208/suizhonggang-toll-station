# T41 P05: read-only outer-shell / overall-proportion audit renders from R02.
# No geometry, materials, or transforms are modified or saved.
import bpy
import json
import time
import hashlib
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend")
OUTPUT_DIR = Path("D:/software/blender/projects/renders/T41_robot_only_p05")
REPORT = Path("D:/software/blender/projects/reports/T41_P05_outer_shell_audit_render_r02.json")
EXPECTED_MODEL_SHA256 = "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c"
SAMPLES = 16
RESOLUTION = (768, 1024)

VIEWS = {
    "front": {"location": (3.8, 0.0, 1.35), "target": (0.0, 0.0, 1.16), "ortho_scale": 2.85},
    "rear": {"location": (-3.8, 0.0, 1.35), "target": (0.0, 0.0, 1.16), "ortho_scale": 2.85},
    "service": {"location": (0.0, 3.8, 1.35), "target": (0.0, 0.0, 1.16), "ortho_scale": 2.85},
    "marking": {"location": (0.0, -3.8, 1.35), "target": (0.0, 0.0, 1.16), "ortho_scale": 2.85},
    "three_quarter": {"location": (3.6, -2.8, 2.05), "target": (0.0, -0.02, 1.16), "ortho_scale": 3.15},
    "top": {"location": (0.0, -0.05, 4.4), "target": (0.0, 0.0, 0.25), "ortho_scale": 1.75},
}

SHELL_OBJECTS = (
    "T41_WHITE_01_cabinet_shell",
    "T41_WHITE_01_top_white_cap",
    "T41_WHITE_01_black_base",
    "T41_R5_front_fascia",
    "T41_R5_front_fascia_trim",
    "T41_R5_rear_frame",
    "T41_R5_marking_panel",
    "T41_R5_service_dark_door",
    "T41_R5_service_door_frame",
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

def world_bounds(obj):
    corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    mins = [min(v[i] for v in corners) for i in range(3)]
    maxs = [max(v[i] for v in corners) for i in range(3)]
    return mins, maxs

def object_record(obj):
    mins, maxs = world_bounds(obj)
    bevels = []
    for modifier in obj.modifiers:
        if modifier.type == "BEVEL":
            bevels.append({
                "name": modifier.name,
                "width_m": round(float(modifier.width), 5),
                "segments": int(modifier.segments),
                "limit_method": modifier.limit_method
            })
    return {
        "name": obj.name,
        "type": obj.type,
        "dimensions_world_m": vec(obj.dimensions),
        "bbox_min_world_m": vec(mins),
        "bbox_max_world_m": vec(maxs),
        "vertices": len(obj.data.vertices) if obj.type == "MESH" else None,
        "polygons": len(obj.data.polygons) if obj.type == "MESH" else None,
        "bevel_modifiers": bevels,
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
if OUTPUT_DIR.exists() and any(OUTPUT_DIR.iterdir()):
    raise FileExistsError("Refusing to overwrite existing P05 renders: " + str(OUTPUT_DIR))

asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if asset is None:
    raise RuntimeError("Standalone robot collection missing")
parts = [obj for obj in asset.all_objects if obj.type in {"MESH", "CURVE", "FONT"}]
if len(parts) != 149:
    raise RuntimeError("Expected 149 robot parts; found " + str(len(parts)))

missing = [name for name in SHELL_OBJECTS if bpy.data.objects.get(name) is None]
if missing:
    raise RuntimeError("Required shell objects missing: " + repr(missing))

shell_records = [object_record(bpy.data.objects[name]) for name in SHELL_OBJECTS]
all_corners = []
for obj in parts:
    all_corners.extend([obj.matrix_world @ Vector(corner) for corner in obj.bound_box])
overall_min = [min(v[i] for v in all_corners) for i in range(3)]
overall_max = [max(v[i] for v in all_corners) for i in range(3)]

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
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

temp = bpy.data.collections.new("T41_P05_TEMP_RENDER_SETUP")
scene.collection.children.link(temp)

floor_mesh = bpy.data.meshes.new("T41_P05_TEMP_FLOOR_MESH")
floor_mesh.from_pydata(
    [(-12.0, -12.0, -0.008), (12.0, -12.0, -0.008),
     (12.0, 12.0, -0.008), (-12.0, 12.0, -0.008)],
    [], [(0, 1, 2, 3)]
)
floor_mesh.update()
floor = bpy.data.objects.new("T41_P05_TEMP_FLOOR", floor_mesh)
temp.objects.link(floor)
floor_mat = bpy.data.materials.new("T41_P05_TEMP_FLOOR_MAT")
floor_mat.diffuse_color = (0.075, 0.082, 0.09, 1.0)
floor_mat.use_nodes = True
floor_bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
floor_bsdf.inputs["Base Color"].default_value = (0.075, 0.082, 0.09, 1.0)
floor_bsdf.inputs["Roughness"].default_value = 0.82
floor.data.materials.append(floor_mat)

if scene.world is None:
    scene.world = bpy.data.worlds.new("T41_P05_TEMP_WORLD")
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (0.22, 0.24, 0.27, 1.0)
background.inputs["Strength"].default_value = 0.32

light_target = (0.0, 0.0, 1.16)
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
    aim(obj, light_target)
    return obj

add_light("T41_P05_KEY", (3.4, -4.0, 4.6), 1350, 4.0, 3.0)
add_light("T41_P05_FILL", (1.0, 4.2, 3.1), 750, 3.5, 3.0)
add_light("T41_P05_RIM", (-3.2, -1.0, 4.0), 1050, 3.0, 2.5)
add_light("T41_P05_TOP", (0.0, 0.0, 5.2), 500, 3.0)

render_records = []
start_all = time.perf_counter()
for view_name, view in VIEWS.items():
    camera_data = bpy.data.cameras.new("T41_P05_" + view_name.upper() + "_CAMERA_DATA")
    camera = bpy.data.objects.new("T41_P05_" + view_name.upper() + "_CAMERA", camera_data)
    temp.objects.link(camera)
    camera.location = view["location"]
    aim(camera, view["target"])
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = view["ortho_scale"]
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

    output = OUTPUT_DIR / (view_name + "_shell_r02.png")
    scene.render.filepath = str(output)
    start = time.perf_counter()
    result = bpy.ops.render.render(write_still=True)
    elapsed = time.perf_counter() - start
    if "FINISHED" not in result or not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("Render failed for " + view_name + ": " + str(result))
    render_records.append({
        "view": view_name,
        "output": str(output),
        "bytes": output.stat().st_size,
        "sha256": sha256_file(output),
        "resolution": list(RESOLUTION),
        "samples": SAMPLES,
        "elapsed_seconds": round(elapsed, 3)
    })
    print("P05_RENDER=" + json.dumps(render_records[-1], ensure_ascii=False))

model_sha_after = sha256_file(MODEL)
if model_sha_after != model_sha_before:
    raise RuntimeError("R02 Blend changed during render")

report = {
    "status": "P05_OUTER_SHELL_REVIEW_RENDER_COMPLETE",
    "phase": "P05",
    "blender_version": bpy.app.version_string,
    "model": str(MODEL),
    "model_bytes": MODEL.stat().st_size,
    "model_sha256_before": model_sha_before,
    "model_sha256_after": model_sha_after,
    "asset_parts": len(parts),
    "shell_objects": shell_records,
    "overall_bbox_min_world_m": vec(overall_min),
    "overall_bbox_max_world_m": vec(overall_max),
    "overall_dimensions_world_m": vec([overall_max[i] - overall_min[i] for i in range(3)]),
    "render_engine": scene.render.engine,
    "device": scene.cycles.device,
    "compute_device_type": prefs.compute_device_type,
    "cuda_devices": [device.name for device in cuda_devices],
    "renders": render_records,
    "total_elapsed_seconds": round(time.perf_counter() - start_all, 3),
    "blend_saved": False,
    "geometry_modified": False,
    "materials_modified": False,
    "visual_review": "PENDING_MANUAL_PHOTO_COMPARISON",
    "user_acceptance": False,
    "physical_1_to_1_verified": False
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("P05_AUDIT_RESULT=" + json.dumps({
    "status": report["status"],
    "report": str(REPORT),
    "model_sha256_unchanged": model_sha_after == model_sha_before,
    "asset_parts": len(parts),
    "render_count": len(render_records),
    "total_elapsed_seconds": report["total_elapsed_seconds"]
}, ensure_ascii=False))
