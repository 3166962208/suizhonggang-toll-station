# T41 white terminal geometry R3
# Source: R2 editable full-scene Blender file.
# Photo-driven corrections: replace simplified front vent slats with repeated
# chevron slots and replace the placeholder front brand mark with a cropped
# decal from the user's own source photo. No public or third-party assets.

import bpy
import bmesh
import os
import json
import math
import hashlib
from array import array
from mathutils import Vector

INPUT_BLEND = r"D:\software\blender\projects\models\T41_white_terminal_geometry_r2.blend"
INPUT_SHA256 = "6c0d15d4844af9a8f20a7f3d6b8ae78e3cf33e18c9910b5a34a155804ad392fb"
PHOTO = r"D:\software\blender\projects\_T40_source\T40\source\user_photos\02_白色自助缴费终端\10_white_terminal_front.jpg"
OUTPUT_BLEND = r"D:\software\blender\projects\models\T41_white_terminal_geometry_r3.blend"
RENDER_DIR = r"D:\software\blender\projects\renders\T41_r3"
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

def remove_object(name):
    obj = bpy.data.objects.get(name)
    if obj is not None:
        bpy.data.objects.remove(obj, do_unlink=True)

def assign_material(obj, material):
    obj.data.materials.clear()
    obj.data.materials.append(material)

def add_bevel(obj, width, segments=2):
    bevel = obj.modifiers.new("R3_precision_slot_edge", "BEVEL")
    bevel.width = width
    bevel.segments = segments
    bevel.limit_method = "ANGLE"
    bevel.harden_normals = True
    normal = obj.modifiers.new("R3_weighted_normals", "WEIGHTED_NORMAL")
    normal.keep_sharp = True
    return obj

def create_chevron_mesh(collection, name, old_vent_obj, columns=6, rows=3):
    old_bounds = bounds_for(old_vent_obj)
    x_front = old_bounds[0][1]
    y_min, y_max = old_bounds[1]
    z_min, z_max = old_bounds[2]
    width = y_max - y_min
    height = z_max - z_min

    # The source photo shows six repeated ">"-shaped openings in each of
    # three rows, with two identical vent fields on the right-hand column.
    pitch_y = 0.034
    pitch_z = 0.045
    arm_length = 0.026
    bar_thickness = 0.0038
    bar_depth = 0.004
    half_width = (arm_length * math.cos(math.radians(30.0))) * 0.5
    half_height = (arm_length * math.sin(math.radians(30.0))) * 0.5

    total_y = (columns - 1) * pitch_y + 2.0 * half_width
    arrow_half_height = 2.0 * half_height
    total_z = (rows - 1) * pitch_z + 2.0 * arrow_half_height
    start_y = (y_min + y_max) * 0.5 - total_y * 0.5 + half_width
    start_z = (z_min + z_max) * 0.5 - total_z * 0.5 + arrow_half_height
    x_center = x_front - bar_depth * 0.5

    vertices = []
    faces = []

    def append_bar(cy, cz, angle_degrees):
        angle = math.radians(angle_degrees)
        long_y = math.cos(angle)
        long_z = math.sin(angle)
        perp_y = -math.sin(angle)
        perp_z = math.cos(angle)
        half_l = arm_length * 0.5
        half_t = bar_thickness * 0.5
        half_d = bar_depth * 0.5

        # local corners: x-depth, long-axis Y, cross-axis thickness
        local = [
            (-half_d, -half_l, -half_t),
            ( half_d, -half_l, -half_t),
            ( half_d,  half_l, -half_t),
            (-half_d,  half_l, -half_t),
            (-half_d, -half_l,  half_t),
            ( half_d, -half_l,  half_t),
            ( half_d,  half_l,  half_t),
            (-half_d,  half_l,  half_t),
        ]
        base = len(vertices)
        for lx, lu, lv in local:
            yy = cy + lu * long_y + lv * perp_y
            zz = cz + lu * long_z + lv * perp_z
            vertices.append((x_center + lx, yy, zz))
        quads = [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ]
        faces.extend(tuple(base + i for i in q) for q in quads)

    for row in range(rows):
        cz = start_z + row * pitch_z
        for col in range(columns):
            cy = start_y + col * pitch_y
            # The apex points toward +Y, which reads as right-facing ">" in
            # the front view looking from +X.
            upper_center_z = cz + half_height
            lower_center_z = cz - half_height
            append_bar(cy, upper_center_z, -30.0)
            append_bar(cy, lower_center_z, 30.0)

    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    mat = bpy.data.materials.get("slot_black")
    if mat is None:
        raise RuntimeError("slot_black material missing.")
    assign_material(obj, mat)
    add_bevel(obj, 0.0007, 2)
    obj["photo_reference"] = "10_white_terminal_front.jpg"
    obj["pattern"] = "6 columns x 3 rows of right-facing chevron slots"
    obj["chevrons"] = columns * rows
    return obj, {
        "bounds_source": [[round(v, 4) for v in axis] for axis in old_bounds],
        "columns": columns,
        "rows": rows,
        "chevrons": columns * rows,
        "bars": columns * rows * 2,
        "pitch_y": pitch_y,
        "pitch_z": pitch_z,
        "arm_length": arm_length,
        "bar_thickness": bar_thickness,
        "depth": bar_depth,
    }

def create_photo_brand_decal(collection, photo_path, photo_hash):
    # Crop only the real blue/cyan logo and the legible "辽宁交投" text.
    # The white photo background is converted to transparency.
    crop_x, crop_y, crop_w, crop_h = 895, 125, 130, 130
    src = bpy.data.images.load(photo_path, check_existing=False)
    src_w, src_h = int(src.size[0]), int(src.size[1])
    if crop_x + crop_w > src_w or crop_y + crop_h > src_h:
        raise RuntimeError("Brand decal crop is outside the source photo.")

    src_pixels = array("f", [0.0]) * (src_w * src_h * 4)
    src.pixels.foreach_get(src_pixels)
    out_pixels = array("f", [0.0]) * (crop_w * crop_h * 4)

    # Blender image pixel arrays are bottom-row first. Convert top-left photo
    # crop coordinates to the same bottom-left pixel convention.
    src_bottom = src_h - crop_y - crop_h
    for y in range(crop_h):
        sy = src_bottom + y
        for x in range(crop_w):
            sx = crop_x + x
            si = (sy * src_w + sx) * 4
            di = (y * crop_w + x) * 4
            r, g, b, _a = src_pixels[si:si + 4]
            neutral = (max(r, g, b) - min(r, g, b)) < 0.12
            brightness = min(r, g, b)
            if neutral and brightness >= 0.94:
                alpha = 0.0
            elif neutral and brightness >= 0.76:
                alpha = max(0.0, min(1.0, (0.94 - brightness) / 0.18))
            else:
                alpha = 1.0
            out_pixels[di] = r
            out_pixels[di + 1] = g
            out_pixels[di + 2] = b
            out_pixels[di + 3] = alpha

    decal_image = bpy.data.images.new(
        "T41_R3_brand_logo_and_text",
        width=crop_w, height=crop_h, alpha=True, float_buffer=False
    )
    decal_image.pixels.foreach_set(out_pixels)
    decal_image.filepath_raw = os.path.join(RENDER_DIR, "T41_R3_brand_decal.png")
    decal_image.file_format = "PNG"
    decal_image.save()
    decal_image.pack()
    bpy.data.images.remove(src)

    mat = bpy.data.materials.new("T41_R3_brand_decal_material")
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf is None:
        raise RuntimeError("Principled BSDF node missing.")
    tex = nodes.new("ShaderNodeTexImage")
    tex.name = "T41_R3_UserPhoto_BrandDecal"
    tex.image = decal_image
    tex.interpolation = "Linear"
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    mat.node_tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.82

    # Reuse the existing logo/text placement envelope on the white right column.
    panel = bpy.data.objects.get(PREFIX + "right_column_panel")
    if panel is None:
        raise RuntimeError("Right column panel missing.")
    panel_bounds = bounds_for(panel)
    x = panel_bounds[0][1] + 0.017
    y_min, y_max = -6.9958, -6.7758
    z_min, z_max = 1.9940, 2.2050

    verts = [
        (x, y_min, z_min),
        (x, y_max, z_min),
        (x, y_max, z_max),
        (x, y_min, z_max),
    ]
    mesh = bpy.data.meshes.new("T41_R3_brand_decal_plane_Mesh")
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    mesh.update()
    uv = mesh.uv_layers.new(name="BrandDecalUV")
    for loop_index, coord in zip(mesh.polygons[0].loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[loop_index].uv = coord
    obj = bpy.data.objects.new("T41_R3_front_brand_photo_decal", mesh)
    collection.objects.link(obj)
    assign_material(obj, mat)
    obj["photo_reference"] = "10_white_terminal_front.jpg"
    obj["photo_sha256"] = photo_hash
    obj["decal_content"] = "Original blue/cyan logo and 辽宁交投 brand text"
    obj["crop_pixels"] = [crop_x, crop_y, crop_w, crop_h]
    return obj, decal_image, mat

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
    data = bpy.data.cameras.new("T41_R3_AUDIT_CAMERA")
    obj = bpy.data.objects.new("T41_R3_AUDIT_CAMERA", data)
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
    raise RuntimeError("R2 input Blend does not exist.")
if sha256_file(INPUT_BLEND).lower() != INPUT_SHA256:
    raise RuntimeError("R2 input SHA-256 mismatch; refusing to proceed.")
if not os.path.isfile(PHOTO):
    raise RuntimeError("User-provided front reference photo missing.")
if bpy.data.filepath and os.path.abspath(bpy.data.filepath).lower() != os.path.abspath(INPUT_BLEND).lower():
    raise RuntimeError("Loaded file is not the specified R2 input.")
if os.path.exists(OUTPUT_BLEND):
    raise RuntimeError("R3 output already exists; refusing to overwrite.")

scene = bpy.context.scene
collection = bpy.data.collections.get(TARGET_COLLECTION)
if collection is None:
    raise RuntimeError("Target collection not found.")
target_before = list(collection.objects)
target_mesh_before = [o for o in target_before if o.type == "MESH"]
if len(target_mesh_before) != 100:
    raise RuntimeError("Expected 100 R2 target meshes, found %d" % len(target_mesh_before))

non_target_signature_before = {
    o.name: tuple(round(v, 6) for row in o.matrix_world for v in row)
    for o in scene.objects if o not in target_before
}
scene_counts_before = {
    "objects": len(scene.objects),
    "meshes": sum(o.type == "MESH" for o in scene.objects),
    "materials": len(bpy.data.materials),
}
photo_hash = sha256_file(PHOTO)
os.makedirs(os.path.dirname(OUTPUT_BLEND), exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)

# Capture original vent placement before deleting the two simplified grids.
vent0 = bpy.data.objects.get(PREFIX + "front_vents_0")
vent1 = bpy.data.objects.get(PREFIX + "front_vents_1")
if vent0 is None or vent1 is None:
    raise RuntimeError("R2 front vent objects not found.")
vent0_bounds = bounds_for(vent0)
vent1_bounds = bounds_for(vent1)

# Build replacement chevron meshes from the original vent bounds, then remove
# the old horizontal slat meshes.
vent0_obj, vent0_spec = create_chevron_mesh(collection, "T41_R3_front_chevrons_upper", vent0, 6, 3)
vent1_obj, vent1_spec = create_chevron_mesh(collection, "T41_R3_front_chevrons_lower", vent1, 6, 3)
remove_object(PREFIX + "front_vents_0")
remove_object(PREFIX + "front_vents_1")

# Replace the placeholder blue/cyan rectangles and separate text plane with
# one accurate photo-derived decal. The user's photo remains local and is not
# copied into the public repository.
for name in [
    PREFIX + "logo_symbol_1",
    PREFIX + "logo_symbol_2",
    PREFIX + "brand_text",
]:
    remove_object(name)
brand_obj, brand_image, brand_material = create_photo_brand_decal(collection, PHOTO, photo_hash)

bpy.context.view_layer.update()
target_after = list(collection.objects)
target_mesh_after = [o for o in target_after if o.type == "MESH"]
expected_target_count = 100 - 2 - 3 + 2 + 1
if len(target_mesh_after) != expected_target_count:
    raise RuntimeError("Unexpected target mesh count after R3: %d (expected %d)" % (len(target_mesh_after), expected_target_count))

non_target_signature_after = {
    o.name: tuple(round(v, 6) for row in o.matrix_world for v in row)
    for o in scene.objects if o.name in non_target_signature_before
}
if non_target_signature_before != non_target_signature_after:
    raise RuntimeError("A non-target scene object transform changed.")
if sha256_file(INPUT_BLEND).lower() != INPUT_SHA256:
    raise RuntimeError("R2 input changed during R3 processing.")

target_points = [
    o.matrix_world @ Vector(c)
    for o in target_mesh_after
    for c in o.bound_box
]
target_bounds = [[min(p[i] for p in target_points), max(p[i] for p in target_points)] for i in range(3)]
target_center = Vector([(a[0] + a[1]) * 0.5 for a in target_bounds])

temp_collection = bpy.data.collections.new("T41_R3_TEMP_RENDER")
scene.collection.children.link(temp_collection)
camera = add_camera(temp_collection)
lights = [
    add_area_light(temp_collection, "T41_R3_KEY", target_center + Vector((3.5, -3.0, 3.8)), target_center, 900, 3.5),
    add_area_light(temp_collection, "T41_R3_FILL", target_center + Vector((2.0, 3.5, 1.8)), target_center, 500, 3.0),
    add_area_light(temp_collection, "T41_R3_RIM", target_center + Vector((-3.0, 0.0, 3.0)), target_center, 600, 2.5),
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

temporary_world = bpy.data.worlds.new("T41_R3_TEMP_WORLD")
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

if sha256_file(INPUT_BLEND).lower() != INPUT_SHA256:
    raise RuntimeError("R2 input changed after R3 save.")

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
    "batch": "T41_white_terminal_geometry_r3",
    "blender_version": bpy.app.version_string,
    "input_blend": INPUT_BLEND,
    "input_sha256": INPUT_SHA256,
    "input_unchanged": True,
    "output_blend": OUTPUT_BLEND,
    "output_bytes": os.path.getsize(OUTPUT_BLEND),
    "output_sha256": sha256_file(OUTPUT_BLEND),
    "photo_reference": PHOTO,
    "photo_sha256": photo_hash,
    "photo_crop_pixels": [895, 125, 130, 130],
    "brand_decal": {
        "object": brand_obj.name,
        "image": brand_image.name,
        "material": brand_material.name,
        "content": "User-photo blue/cyan logo and 辽宁交投 text",
    },
    "vent_geometry": {
        "upper": vent0_spec,
        "lower": vent1_spec,
        "total_chevrons": vent0_spec["chevrons"] + vent1_spec["chevrons"],
        "total_bars": vent0_spec["bars"] + vent1_spec["bars"],
    },
    "scene_counts_before": scene_counts_before,
    "scene_objects_after": len(scene.objects),
    "scene_meshes_after": sum(o.type == "MESH" for o in scene.objects),
    "target_meshes_before": len(target_mesh_before),
    "target_meshes_after": len(target_mesh_after),
    "non_target_object_transforms_unchanged": non_target_signature_before == non_target_signature_after,
    "final_material_lighting_polish": False,
    "geometry_1to1_accepted": False,
    "render_files": render_files,
}
report_path = os.path.join(RENDER_DIR, "T41_geometry_r3_audit.json")
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print("T41_R3_COMPLETE")
print("OUTPUT_BLEND", OUTPUT_BLEND)
print("OUTPUT_SHA256", report["output_sha256"])
print("TARGET_MESHES", len(target_mesh_after))
print("CHEVRONS", report["vent_geometry"]["total_chevrons"])
print("BARS", report["vent_geometry"]["total_bars"])
print("PHOTO_BRAND_DECAL", brand_obj.name)
print("PHOTO_SHA256", photo_hash)
print("NON_TARGET_TRANSFORMS_UNCHANGED", report["non_target_object_transforms_unchanged"])
print("INPUT_R2_UNCHANGED", report["input_unchanged"])
print("RENDERS", len(render_files))
