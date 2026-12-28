# T41 white terminal geometry R2
# Source: R1 full-scene editable Blender file. R2 corrects photo-visible service-side
# geometry, front card-slot colors, and visible panel fasteners.
# No source overwrite, no external assets, no final material/lighting polish.

import bpy
import os
import json
import math
import hashlib
from mathutils import Vector

INPUT_BLEND = r"D:\software\blender\projects\models\T41_white_terminal_geometry_r1.blend"
INPUT_SHA256 = "23d25900683756eafacd559981b01d8b4bf418a8571007e43dcaf4bfbda201a9"
OUTPUT_BLEND = r"D:\software\blender\projects\models\T41_white_terminal_geometry_r2.blend"
RENDER_DIR = r"D:\software\blender\projects\renders\T41_r2"
TARGET_COLLECTION = "T41_WHITE_TERMINAL"
PREFIX = "T41_WHITE_01_"

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def bounds_for(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return [[min(p[i] for p in pts), max(p[i] for p in pts)] for i in range(3)]

def collection_link_only(obj, collection):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)

def assign_material(obj, material_name):
    mat = bpy.data.materials.get(material_name)
    if mat is None:
        raise RuntimeError("Required material not found: " + material_name)
    obj.data.materials.clear()
    obj.data.materials.append(mat)

def get_or_create_graphite():
    mat = bpy.data.materials.get("T41_graphite_side_panel")
    if mat is None:
        mat = bpy.data.materials.new("T41_graphite_side_panel")
        mat.diffuse_color = (0.105, 0.12, 0.135, 1.0)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (0.105, 0.12, 0.135, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.52
    return mat

def add_bevel(obj, width, segments=3):
    bevel = obj.modifiers.new("R2_precision_edge_bevel", "BEVEL")
    bevel.width = width
    bevel.segments = segments
    bevel.limit_method = "ANGLE"
    bevel.harden_normals = True
    normal = obj.modifiers.new("R2_weighted_corner_normals", "WEIGHTED_NORMAL")
    normal.keep_sharp = True
    return obj

def add_cube(collection, name, location, dimensions, material_name, bevel_width):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.name = name + "_Mesh"
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign_material(obj, material_name)
    collection_link_only(obj, collection)
    if bevel_width > 0:
        add_bevel(obj, bevel_width, 3)
    return obj

def add_cylinder(collection, name, location, radius, depth, material_name, rotation):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=radius, depth=depth,
        location=location, rotation=rotation
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.name = name + "_Mesh"
    assign_material(obj, material_name)
    collection_link_only(obj, collection)
    add_bevel(obj, min(radius * 0.18, depth * 0.22), 2)
    return obj

def remove_object(name):
    obj = bpy.data.objects.get(name)
    if obj is not None:
        bpy.data.objects.remove(obj, do_unlink=True)

def add_front_fasteners(collection, object_name, label, margin, radius=0.006):
    panel = bpy.data.objects.get(object_name)
    if panel is None:
        raise RuntimeError("Missing front panel for fasteners: " + object_name)
    b = bounds_for(panel)
    x_face = b[0][1]
    y_positions = (b[1][0] + margin, b[1][1] - margin)
    z_positions = (b[2][0] + margin, b[2][1] - margin)
    created = []
    for row, z in enumerate(z_positions):
        for col, y in enumerate(y_positions):
            name = "T41_R2_" + label + "_screw_%02d" % (row * 2 + col + 1)
            add_cylinder(
                collection, name,
                (x_face, y, z), radius, 0.004,
                "silver_light", (0.0, math.pi / 2.0, 0.0)
            )
            created.append(name)
    return created

def add_side_fasteners(collection, label, x_positions, z_positions, y_face):
    created = []
    for row, z in enumerate(z_positions):
        for col, x in enumerate(x_positions):
            name = "T41_R2_" + label + "_screw_%02d" % (row * 2 + col + 1)
            add_cylinder(
                collection, name,
                (x, y_face, z), 0.008, 0.004,
                "silver_light", (-math.pi / 2.0, 0.0, 0.0)
            )
            created.append(name)
    return created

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

def add_camera(collection):
    data = bpy.data.cameras.new("T41_R2_AUDIT_CAMERA")
    obj = bpy.data.objects.new("T41_R2_AUDIT_CAMERA", data)
    collection.objects.link(obj)
    return obj

def render_view(scene, camera, filename, location, target, ortho_scale):
    camera.location = location
    aim(camera, target)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = ortho_scale
    scene.camera = camera
    scene.render.filepath = os.path.join(RENDER_DIR, filename)
    bpy.ops.render.render(write_still=True)

if bpy.app.version_string != "5.3.1":
    raise RuntimeError("Expected Blender 5.3.1, got " + bpy.app.version_string)
if not os.path.isfile(INPUT_BLEND):
    raise RuntimeError("R1 input Blend does not exist.")
if sha256_file(INPUT_BLEND).lower() != INPUT_SHA256:
    raise RuntimeError("R1 input SHA-256 mismatch; refusing to proceed.")
if bpy.data.filepath and os.path.abspath(bpy.data.filepath).lower() != os.path.abspath(INPUT_BLEND).lower():
    raise RuntimeError("Loaded file is not the specified R1 input.")
if os.path.exists(OUTPUT_BLEND):
    raise RuntimeError("R2 output already exists; refusing to overwrite.")

scene = bpy.context.scene
collection = bpy.data.collections.get(TARGET_COLLECTION)
if collection is None:
    raise RuntimeError("Target collection not found: " + TARGET_COLLECTION)

target_before = list(collection.objects)
target_mesh_before = [o for o in target_before if o.type == "MESH"]
if len(target_mesh_before) != 87:
    raise RuntimeError("Expected 87 R1 target meshes, found %d" % len(target_mesh_before))

non_target_signature_before = {
    o.name: tuple(round(v, 6) for row in o.matrix_world for v in row)
    for o in scene.objects if o not in target_before
}
scene_counts_before = {
    "objects": len(scene.objects),
    "meshes": sum(o.type == "MESH" for o in scene.objects),
    "materials": len(bpy.data.materials),
}

# 1) Correct the service-side access door to match user photo 12:
# a single dark inset door, white outer casing, one compact pull handle,
# blue vertical edge strip retained at the same photo-visible side.
outer = bpy.data.objects.get(PREFIX + "side_access_outer")
led = bpy.data.objects.get(PREFIX + "side_blue_led")
if outer is None or led is None:
    raise RuntimeError("Service-side frame or blue LED is missing.")
outer_bounds = bounds_for(outer)
x_min, x_max = outer_bounds[0]
y_min, y_max = outer_bounds[1]
z_min, z_max = outer_bounds[2]
cx = (x_min + x_max) * 0.5
cz = (z_min + z_max) * 0.5
outer_front_y = y_max
assign_material(outer, "white_shell")

old_service_names = [
    PREFIX + "side_access_left_door",
    PREFIX + "side_access_right_door",
    PREFIX + "side_access_seam",
    PREFIX + "side_access_handle",
]
old_service_names += [
    PREFIX + "side_left_hinge_" + str(i) for i in range(3)
]
old_service_names += [
    PREFIX + "side_right_hinge_" + str(i) for i in range(3)
]
for name in old_service_names:
    remove_object(name)

door_width = (x_max - x_min) - 0.045
door_height = (z_max - z_min) - 0.080
door_depth = 0.012
door_cx = cx
door_cz = cz
door_cy = outer_front_y + 0.0055
door_front_y = door_cy + door_depth * 0.5

door = add_cube(
    collection,
    "T41_R2_service_side_single_dark_door",
    (door_cx, door_cy, door_cz),
    (door_width, door_depth, door_height),
    "black",
    0.012
)
door["photo_reference"] = "12_white_terminal_side_door.webp"
door["geometry_note"] = "Single dark service door replacing the inaccurate white double-door layout."

# Compact recessed pull handle; avoid the oversized R1 handle.
add_cube(
    collection, "T41_R2_service_handle_base",
    (door_cx, door_front_y + 0.004, door_cz - 0.055),
    (0.052, 0.008, 0.145), "silver_dark", 0.006
)
add_cube(
    collection, "T41_R2_service_handle_pull",
    (door_cx, door_front_y + 0.020, door_cz - 0.055),
    (0.014, 0.026, 0.088), "silver_light", 0.005
)

door_xs = (door_cx - door_width * 0.5 + 0.025, door_cx + door_width * 0.5 - 0.025)
door_zs = (door_cz - door_height * 0.5 + 0.035, door_cz + door_height * 0.5 - 0.035)
add_side_fasteners(collection, "service_door", door_xs, door_zs, door_front_y)

# 2) Correct the visible card slot construction: yellow bezel, black aperture.
card_frame_names = [
    PREFIX + "upper_workstation_card_slot_frame",
    PREFIX + "lower_workstation_card_slot_frame",
]
card_slot_names = [
    PREFIX + "upper_workstation_card_slot",
    PREFIX + "lower_workstation_card_slot",
]
for name in card_frame_names:
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise RuntimeError("Missing card slot frame: " + name)
    assign_material(obj, "yellow")
for name in card_slot_names:
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise RuntimeError("Missing card slot aperture: " + name)
    assign_material(obj, "slot_black")

# 3) Photo 13 shows a dark graphite side-marking panel, not a light metallic panel.
marking_panel = bpy.data.objects.get(PREFIX + "side_marking_panel")
if marking_panel is None:
    raise RuntimeError("Side marking panel is missing.")
graphite = get_or_create_graphite()
marking_panel.data.materials.clear()
marking_panel.data.materials.append(graphite)

# 4) Add the small visible corner fasteners shown on both screens and both
# workstation plates. Their positions are derived from the existing panel bounds.
front_fasteners = []
front_fasteners += add_front_fasteners(
    collection, PREFIX + "upper_screen_bezel", "upper_screen", 0.032, 0.006
)
front_fasteners += add_front_fasteners(
    collection, PREFIX + "lower_screen_bezel", "lower_screen", 0.032, 0.006
)
front_fasteners += add_front_fasteners(
    collection, PREFIX + "upper_workstation_panel", "upper_workstation", 0.034, 0.006
)
front_fasteners += add_front_fasteners(
    collection, PREFIX + "lower_workstation_panel", "lower_workstation", 0.034, 0.006
)

bpy.context.view_layer.update()
target_after = list(collection.objects)
target_mesh_after = [o for o in target_after if o.type == "MESH"]
if len(target_mesh_after) != 87 - len(old_service_names) + 1 + 2 + 4 + len(front_fasteners):
    raise RuntimeError("Unexpected target mesh count after R2 geometry edits.")

non_target_signature_after = {
    o.name: tuple(round(v, 6) for row in o.matrix_world for v in row)
    for o in scene.objects if o.name in non_target_signature_before
}
if non_target_signature_before != non_target_signature_after:
    raise RuntimeError("A non-target scene object transform changed.")
if sha256_file(INPUT_BLEND).lower() != INPUT_SHA256:
    raise RuntimeError("R1 input file changed during processing.")

# Save a temporary clean R2 copy before rendering; render setup is removed below.
os.makedirs(os.path.dirname(OUTPUT_BLEND), exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)

target_points = [
    o.matrix_world @ Vector(c)
    for o in target_mesh_after
    for c in o.bound_box
]
target_bounds = [[min(p[i] for p in target_points), max(p[i] for p in target_points)] for i in range(3)]
target_center = Vector([(a[0] + a[1]) * 0.5 for a in target_bounds])

temp_collection = bpy.data.collections.new("T41_R2_TEMP_RENDER")
scene.collection.children.link(temp_collection)
camera = add_camera(temp_collection)
lights = [
    add_area_light(temp_collection, "T41_R2_KEY", target_center + Vector((3.5, -3.0, 3.8)), target_center, 900, 3.5),
    add_area_light(temp_collection, "T41_R2_FILL", target_center + Vector((2.0, 3.5, 1.8)), target_center, 500, 3.0),
    add_area_light(temp_collection, "T41_R2_RIM", target_center + Vector((-3.0, 0.0, 3.0)), target_center, 600, 2.5),
]
temp_objects = list(temp_collection.objects)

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
saved_samples = scene.cycles.samples
saved_denoising = scene.cycles.use_denoising
saved_cycles_device = scene.cycles.device
saved_world = scene.world
saved_hide_render = {o.name: o.hide_render for o in scene.objects if o not in temp_objects}

temporary_world = bpy.data.worlds.new("T41_R2_TEMP_WORLD")
temporary_world.use_nodes = True
bg = temporary_world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.12, 0.14, 0.17, 1.0)
    bg.inputs["Strength"].default_value = 0.65

try:
    scene.world = temporary_world
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 900
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    for obj in scene.objects:
        if obj.type == "MESH" and obj not in target_after:
            obj.hide_render = True
        elif obj.type in {"CAMERA", "LIGHT"} and obj not in temp_objects:
            obj.hide_render = True
        else:
            obj.hide_render = False

    render_view(scene, camera, "01_front_detail.png", target_center + Vector((4.5, 0.0, 0.0)), target_center, 2.95)
    render_view(scene, camera, "02_service_side_door.png", target_center + Vector((0.0, 4.5, 0.0)), target_center, 2.95)
    render_view(scene, camera, "03_side_marking.png", target_center + Vector((0.0, -4.5, 0.0)), target_center, 2.95)
    render_view(scene, camera, "04_rear.png", target_center + Vector((-4.5, 0.0, 0.0)), target_center, 2.95)
    render_view(scene, camera, "05_front_closeup.png", target_center + Vector((3.2, 0.0, 0.0)), target_center, 2.45)
finally:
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
    scene.cycles.samples = saved_samples
    scene.cycles.use_denoising = saved_denoising
    scene.cycles.device = saved_cycles_device
    scene.world = saved_world
    for obj in list(temp_collection.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(temp_collection)
    bpy.data.worlds.remove(temporary_world)
    bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND)

# Post-save integrity checks and audit report.
if sha256_file(INPUT_BLEND).lower() != INPUT_SHA256:
    raise RuntimeError("R1 input baseline changed after save.")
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
    "batch": "T41_white_terminal_geometry_r2",
    "blender_version": bpy.app.version_string,
    "input_blend": INPUT_BLEND,
    "input_sha256": INPUT_SHA256,
    "input_unchanged": True,
    "output_blend": OUTPUT_BLEND,
    "output_bytes": os.path.getsize(OUTPUT_BLEND),
    "output_sha256": sha256_file(OUTPUT_BLEND),
    "scene_counts_before": scene_counts_before,
    "scene_objects_after": len(scene.objects),
    "scene_meshes_after": sum(o.type == "MESH" for o in scene.objects),
    "target_meshes_before": len(target_mesh_before),
    "target_meshes_after": len(target_mesh_after),
    "removed_old_service_objects": old_service_names,
    "added_front_fasteners": front_fasteners,
    "added_service_fasteners": 4,
    "service_door": {
        "style": "single dark inset door",
        "dimensions_xyz": [round(door_width, 4), round(door_depth, 4), round(door_height, 4)],
        "center_xyz": [round(door_cx, 4), round(door_cy, 4), round(door_cz, 4)],
        "photo_reference": "12_white_terminal_side_door.webp",
        "blue_edge_led_retained": True,
    },
    "card_slot_material_correction": {
        "frame": "yellow",
        "aperture": "slot_black",
        "photo_reference": "10_white_terminal_front.jpg",
    },
    "side_marking_material": "T41_graphite_side_panel",
    "non_target_object_transforms_unchanged": non_target_signature_before == non_target_signature_after,
    "final_material_lighting_polish": False,
    "geometry_1to1_accepted": False,
    "render_files": render_files,
    "next_geometry_review": [
        "Compare the new single black service door and retained blue edge strip with photo 12.",
        "Compare screen and workstation corner fasteners with the front close-up photo.",
        "Review exact label/logo and absolute dimensions only after the geometry is approved."
    ],
}
report_path = os.path.join(RENDER_DIR, "T41_geometry_r2_audit.json")
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print("T41_R2_COMPLETE")
print("OUTPUT_BLEND", OUTPUT_BLEND)
print("OUTPUT_SHA256", report["output_sha256"])
print("TARGET_MESHES", len(target_mesh_after))
print("SERVICE_DOOR_STYLE", report["service_door"]["style"])
print("CARD_SLOT_FRAME/APERTURE", "yellow/slot_black")
print("FRONT_FASTENERS", len(front_fasteners))
print("NON_TARGET_TRANSFORMS_UNCHANGED", report["non_target_object_transforms_unchanged"])
print("INPUT_R1_UNCHANGED", report["input_unchanged"])
print("RENDERS", len(render_files))
