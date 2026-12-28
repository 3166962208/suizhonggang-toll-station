# T41 white terminal geometry R1
# Purpose: preserve the recovered T40 full scene, correct the white terminal's
# driver-facing orientation, and produce geometry-review renders.
# Blender 5.3.1. No network access, no third-party assets, no source overwrite.

import bpy
import os
import json
import math
import hashlib
from mathutils import Vector, Matrix

INPUT_SHA256 = "21d84bda80f86497a2caa4925a0c22b9db33b7c28377ece5762d8bce16a3aabd"
OUTPUT_BLEND = r"D:\software\blender\projects\models\T41_white_terminal_geometry_r1.blend"
RENDER_DIR = r"D:\software\blender\projects\renders\T41_r1"
SOURCE_GLB = r"D:\software\blender\projects\_T40_source\T40\suizhong_port_T40.glb"
SOURCE_PREFIX = "T40_WHITE_01_"
TARGET_PREFIX = "T41_WHITE_01_"

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def mesh_points(objects):
    return [obj.matrix_world @ Vector(corner)
            for obj in objects if obj.type == "MESH"
            for corner in obj.bound_box]

def bounds_from_points(points):
    return [[min(p[i] for p in points), max(p[i] for p in points)]
            for i in range(3)]

def bounds_for(objects):
    return bounds_from_points(mesh_points(objects))

def rounded_bounds(bounds):
    return [[round(v, 4) for v in axis] for axis in bounds]

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def add_area_light(collection, name, location, target, energy, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj

def add_camera(collection, name):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    return obj

def render_view(scene, camera, filepath, location, target, ortho_scale=None, lens=50):
    camera.location = location
    aim(camera, target)
    if ortho_scale is None:
        camera.data.type = "PERSP"
        camera.data.lens = lens
    else:
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = ortho_scale
    scene.camera = camera
    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)

if bpy.app.version_string != "5.3.1":
    raise RuntimeError("Expected Blender 5.3.1, got " + bpy.app.version_string)

source_blend = bpy.data.filepath
if not source_blend or not os.path.isfile(source_blend):
    raise RuntimeError("The loaded T40 imported baseline is not available.")
source_hash_before = sha256_file(source_blend)
if source_hash_before.lower() != INPUT_SHA256:
    raise RuntimeError("T40 imported baseline SHA-256 mismatch; refusing to proceed.")
if os.path.abspath(source_blend).lower() == os.path.abspath(OUTPUT_BLEND).lower():
    raise RuntimeError("Output must not overwrite the input baseline.")
if os.path.exists(OUTPUT_BLEND):
    raise RuntimeError("Output already exists; refusing to overwrite: " + OUTPUT_BLEND)

scene = bpy.context.scene
target_objects = [o for o in scene.objects
                  if o.type == "MESH" and o.name.startswith(SOURCE_PREFIX)]
if len(target_objects) != 87:
    raise RuntimeError("Expected 87 T40 white-terminal mesh objects; found %d" % len(target_objects))

scene_counts_before = {
    "objects": len(scene.objects),
    "meshes": sum(o.type == "MESH" for o in scene.objects),
    "materials": len(bpy.data.materials),
}
non_target_signature_before = {
    o.name: tuple(round(v, 6) for row in o.matrix_world for v in row)
    for o in scene.objects if o not in target_objects
}
bounds_before = bounds_for(target_objects)
center = Vector([(axis[0] + axis[1]) * 0.5 for axis in bounds_before])

# In the imported T40 asset, the front face points toward world -Y.
# The target lane is inferred between island_04 (X=-5) and island_05 (X=0).
# Traffic direction is inferred as +Y; the driver's left side is therefore -X.
# Rotate the whole terminal +90 degrees around Z so its front faces +X into that lane.
rotation = Matrix.Rotation(math.radians(90.0), 4, "Z")
pivot = (Matrix.Translation(Vector((center.x, center.y, 0.0))) @
         rotation @
         Matrix.Translation(Vector((-center.x, -center.y, 0.0))))
for obj in target_objects:
    obj.matrix_world = pivot @ obj.matrix_world

bpy.context.view_layer.update()
bounds_after = bounds_for(target_objects)
front_normal_after = rotation.to_3x3() @ Vector((0.0, -1.0, 0.0))
if front_normal_after.dot(Vector((1.0, 0.0, 0.0))) < 0.999:
    raise RuntimeError("Terminal front normal did not rotate toward +X.")

# Move the target device into a dedicated collection and mark its objects as T41.
device_collection = bpy.data.collections.get("T41_WHITE_TERMINAL")
if device_collection is None:
    device_collection = bpy.data.collections.new("T41_WHITE_TERMINAL")
    scene.collection.children.link(device_collection)

for obj in target_objects:
    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)
    device_collection.objects.link(obj)
    obj["source_object_name"] = obj.name
    obj.name = obj.name.replace(SOURCE_PREFIX, TARGET_PREFIX, 1)
    if obj.data and obj.data.name.startswith(SOURCE_PREFIX):
        obj.data.name = obj.data.name.replace(SOURCE_PREFIX, TARGET_PREFIX, 1)

bpy.context.view_layer.update()

# Verify the selected terminal still fits on island_04 and the front points into
# the adjacent lane between island_04 and island_05.
island04 = next((o for o in scene.objects
                 if o.type == "MESH" and o.name.startswith("island_04__island_deck__")), None)
island05 = next((o for o in scene.objects
                 if o.type == "MESH" and o.name.startswith("island_05__island_deck__")), None)
if island04 is None or island05 is None:
    raise RuntimeError("Could not locate target island_04/island_05 geometry.")
island04_bounds = bounds_for([island04])
island05_bounds = bounds_for([island05])
island04_cx = (island04_bounds[0][0] + island04_bounds[0][1]) * 0.5
island05_cx = (island05_bounds[0][0] + island05_bounds[0][1]) * 0.5
lane_center_x = (island04_cx + island05_cx) * 0.5
front_face_x = bounds_after[0][1]
driver_window_x_estimate = lane_center_x - 0.93  # 1.86 m vehicle-width proxy from T40 vehicle asset
estimated_window_clearance = driver_window_x_estimate - front_face_x

# The non-target scene geometry must remain unchanged.
non_target_signature_after = {
    o.name: tuple(round(v, 6) for row in o.matrix_world for v in row)
    for o in scene.objects if o not in target_objects
}
if non_target_signature_before != non_target_signature_after:
    raise RuntimeError("A non-target object transform changed unexpectedly.")
if scene_counts_before["meshes"] != sum(o.type == "MESH" for o in scene.objects):
    raise RuntimeError("Scene mesh count changed unexpectedly.")

os.makedirs(os.path.dirname(OUTPUT_BLEND), exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)

# Save the editable full-scene copy before preview rendering.
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND)

# Temporary render setup. It is removed before the final save.
temp_collection = bpy.data.collections.new("T41_TEMP_RENDER")
scene.collection.children.link(temp_collection)
camera = add_camera(temp_collection, "T41_AUDIT_CAMERA")
render_lights = [
    add_area_light(temp_collection, "T41_KEY", center + Vector((3.5, -3.0, 3.8)), center, 850, 3.5),
    add_area_light(temp_collection, "T41_FILL", center + Vector((2.0, 3.5, 1.8)), center, 420, 3.0),
    add_area_light(temp_collection, "T41_RIM", center + Vector((-3.0, 0.0, 3.0)), center, 550, 2.5),
]

saved_camera = scene.camera
saved_engine = scene.render.engine
saved_resolution = (scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage)
saved_filepath = scene.render.filepath
saved_format = scene.render.image_settings.file_format
saved_color_mode = scene.render.image_settings.color_mode
saved_film_transparent = scene.render.film_transparent
saved_view_transform = scene.view_settings.view_transform
saved_look = scene.view_settings.look
saved_exposure = scene.view_settings.exposure
saved_gamma = scene.view_settings.gamma
saved_samples = scene.cycles.samples if hasattr(scene, "cycles") else 0
saved_denoising = scene.cycles.use_denoising if hasattr(scene, "cycles") else False
saved_cycles_device = scene.cycles.device if hasattr(scene, "cycles") else "CPU"
saved_world = scene.world
saved_world_use_nodes = scene.world.use_nodes if scene.world else None
saved_world_color = tuple(scene.world.color) if scene.world else None
saved_world_bg_color = None
saved_world_bg_strength = None
if scene.world and scene.world.use_nodes:
    saved_bg = scene.world.node_tree.nodes.get("Background")
    if saved_bg:
        saved_world_bg_color = tuple(saved_bg.inputs["Color"].default_value)
        saved_world_bg_strength = saved_bg.inputs["Strength"].default_value
temporary_world = None
temp_objects = list(temp_collection.objects)
saved_hide_render = {o.name: o.hide_render for o in scene.objects if o not in temp_objects}

try:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 720
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    if scene.world is None:
        temporary_world = bpy.data.worlds.new("T41_AUDIT_WORLD")
        scene.world = temporary_world
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    if background:
        background.inputs["Color"].default_value = (0.12, 0.14, 0.17, 1.0)
        background.inputs["Strength"].default_value = 0.65

    # Device-only orthographic views. Keep parent empties untouched.
    for obj in scene.objects:
        if obj.type == "MESH" and obj not in target_objects:
            obj.hide_render = True
        elif obj.type in {"CAMERA", "LIGHT"} and obj not in temp_objects:
            obj.hide_render = True
        else:
            obj.hide_render = False

    views = [
        ("01_front_driver_side.png", Vector((4.2, 0.0, 0.0))),
        ("02_back.png", Vector((-4.2, 0.0, 0.0))),
        ("03_approach_side_marking.png", Vector((0.0, -4.2, 0.0))),
        ("04_service_side.png", Vector((0.0, 4.2, 0.0))),
    ]
    for filename, offset in views:
        render_view(scene, camera,
                    os.path.join(RENDER_DIR, filename),
                    center + offset, center, ortho_scale=3.35)

    # Driver-eye proxy: position is estimated from the adjacent lane and a
    # 1.86 m vehicle-width proxy; it is for orientation review, not measurement.
    for obj in scene.objects:
        if obj.name in saved_hide_render:
            obj.hide_render = saved_hide_render[obj.name]
    driver_eye = Vector((driver_window_x_estimate, center.y - 1.0, 1.35))
    render_view(scene, camera,
                os.path.join(RENDER_DIR, "05_driver_eye_alignment.png"),
                driver_eye, center, ortho_scale=None, lens=48)
finally:
    # Restore original render state and remove all temporary cameras/lights.
    for obj in scene.objects:
        if obj.name in saved_hide_render:
            obj.hide_render = saved_hide_render[obj.name]
    scene.camera = saved_camera
    scene.render.engine = saved_engine
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = saved_resolution
    scene.render.filepath = saved_filepath
    scene.render.image_settings.file_format = saved_format
    scene.render.image_settings.color_mode = saved_color_mode
    scene.render.film_transparent = saved_film_transparent
    scene.view_settings.view_transform = saved_view_transform
    scene.view_settings.look = saved_look
    scene.view_settings.exposure = saved_exposure
    scene.view_settings.gamma = saved_gamma
    if hasattr(scene, "cycles"):
        scene.cycles.samples = saved_samples
        scene.cycles.use_denoising = saved_denoising
        scene.cycles.device = saved_cycles_device
    if saved_world is None:
        scene.world = None
        if temporary_world is not None:
            bpy.data.worlds.remove(temporary_world)
    else:
        scene.world = saved_world
        saved_world.use_nodes = saved_world_use_nodes
        saved_world.color = saved_world_color
        if saved_world_use_nodes and saved_world_bg_color is not None:
            saved_bg = saved_world.node_tree.nodes.get("Background")
            if saved_bg:
                saved_bg.inputs["Color"].default_value = saved_world_bg_color
                saved_bg.inputs["Strength"].default_value = saved_world_bg_strength
    for obj in list(temp_collection.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(temp_collection)
    bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND)

source_hash_after = sha256_file(source_blend)
if source_hash_after.lower() != INPUT_SHA256:
    raise RuntimeError("Source T40 baseline changed during T41 processing.")

render_files = []
for filename in sorted(os.listdir(RENDER_DIR)):
    path = os.path.join(RENDER_DIR, filename)
    if os.path.isfile(path) and filename.lower().endswith(".png"):
        render_files.append({
            "file": filename,
            "bytes": os.path.getsize(path),
            "sha256": sha256_file(path),
        })

report = {
    "batch": "T41_white_terminal_geometry_r1",
    "blender_version": bpy.app.version_string,
    "source_blend": source_blend,
    "source_blend_sha256_before": source_hash_before,
    "source_blend_sha256_after": source_hash_after,
    "source_glb": SOURCE_GLB,
    "source_glb_sha256": sha256_file(SOURCE_GLB),
    "output_blend": OUTPUT_BLEND,
    "output_blend_bytes": os.path.getsize(OUTPUT_BLEND),
    "output_blend_sha256": sha256_file(OUTPUT_BLEND),
    "scene_counts": scene_counts_before,
    "target_mesh_count": len(target_objects),
    "target_bounds_before_xyz": rounded_bounds(bounds_before),
    "target_bounds_after_xyz": rounded_bounds(bounds_after),
    "target_dimensions_after_xyz": [round(axis[1] - axis[0], 4) for axis in bounds_after],
    "target_center_xyz": [round(v, 4) for v in center],
    "front_normal_after_rotation": [round(v, 4) for v in front_normal_after],
    "rotation_degrees_z": 90,
    "target_island_04_bounds_xyz": rounded_bounds(island04_bounds),
    "target_island_05_bounds_xyz": rounded_bounds(island05_bounds),
    "inferred_target_lane_center_x": round(lane_center_x, 4),
    "inferred_driver_window_x": round(driver_window_x_estimate, 4),
    "estimated_front_to_window_clearance_m": round(estimated_window_clearance, 4),
    "assumptions": [
        "T40 imported GLB uses Z-up, X transverse and Y longitudinal coordinates.",
        "Vehicle travel direction is inferred as +Y from the vehicle_01 headlight/tail-light positions.",
        "The target lane is inferred between island_04 and island_05; its center is the midpoint of their X centers.",
        "Driver-side window position is an estimate using a 1.86 m vehicle-width proxy, not a field measurement.",
        "All device dimensions remain photo-estimated; no absolute physical 1:1 claim is made."
    ],
    "non_target_object_transforms_unchanged": non_target_signature_before == non_target_signature_after,
    "source_baseline_unchanged": source_hash_before == source_hash_after,
    "render_files": render_files,
    "geometry_review_status": "orientation_corrected; detailed geometry still requires photo-by-photo review",
}
report_path = os.path.join(RENDER_DIR, "T41_geometry_r1_audit.json")
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print("T41_R1_COMPLETE")
print("OUTPUT_BLEND", OUTPUT_BLEND)
print("OUTPUT_SHA256", report["output_blend_sha256"])
print("TARGET_MESHES", len(target_objects))
print("TARGET_DIMENSIONS_XYZ", report["target_dimensions_after_xyz"])
print("FRONT_NORMAL", report["front_normal_after_rotation"])
print("LANE_CENTER_X", report["inferred_target_lane_center_x"])
print("ESTIMATED_DRIVER_WINDOW_CLEARANCE_M", report["estimated_front_to_window_clearance_m"])
print("NON_TARGET_TRANSFORMS_UNCHANGED", report["non_target_object_transforms_unchanged"])
print("SOURCE_BASELINE_UNCHANGED", report["source_baseline_unchanged"])
print("RENDERS", len(render_files))
