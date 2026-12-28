# T41 white terminal geometry R4
# Focus: rebuild the front function assemblies from the user's photo 10.
# R3 is preserved; this script writes a separate R4 Blend and render set.

import bpy
import bmesh
import os
import json
import math
import hashlib
from mathutils import Vector

INPUT_BLEND = r"D:\software\blender\projects\models\T41_white_terminal_geometry_r3.blend"
INPUT_SHA256 = "c7e6c90bdaa70d59e8babe3c946db87bc408e10cc650649a4a6645bb9422b8b6"
PHOTO = r"D:\software\blender\projects\_T40_source\T40\source\user_photos\02_白色自助缴费终端\10_white_terminal_front.jpg"
PHOTO_SHA256 = "045796cdfc2ff6993dd4298dac3a0c2352a65f1cc09536623ed7b98586b4f6c0"
OUTPUT_BLEND = r"D:\software\blender\projects\models\T41_white_terminal_geometry_r4.blend"
RENDER_DIR = r"D:\software\blender\projects\renders\T41_r4"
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

def center_dims(obj):
    b = bounds_for(obj)
    return (
        tuple((a[0] + a[1]) * 0.5 for a in b),
        tuple(a[1] - a[0] for a in b),
    )

def set_world_bounds(obj, center, dims):
    if obj.type != "MESH":
        raise RuntimeError("set_world_bounds expects mesh: " + obj.name)
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    mw = obj.matrix_world.copy()
    inv = mw.inverted()
    old_center, old_dims = center_dims(obj)
    for v in obj.data.vertices:
        p = mw @ v.co
        q = []
        for axis in range(3):
            if old_dims[axis] > 1e-8:
                q.append(center[axis] + (p[axis] - old_center[axis]) * dims[axis] / old_dims[axis])
            else:
                q.append(center[axis])
        v.co = inv @ Vector(q)
    obj.data.update()
    bpy.context.view_layer.update()

def assign_material(obj, material_name):
    mat = bpy.data.materials.get(material_name)
    if mat is None:
        raise RuntimeError("Material missing: " + material_name)
    if hasattr(obj.data, "materials"):
        obj.data.materials.clear()
        obj.data.materials.append(mat)

def add_bevel(obj, width, segments=4):
    if obj.type != "MESH":
        return
    if any(m.name.startswith("R4_edge_bevel") for m in obj.modifiers):
        return
    dims = tuple(max(1e-5, float(v)) for v in obj.dimensions)
    width = min(width, min(dims) * 0.42)
    if width <= 1e-5:
        return
    bevel = obj.modifiers.new("R4_edge_bevel_" + obj.name[-24:], "BEVEL")
    bevel.width = width
    bevel.segments = segments
    bevel.limit_method = "ANGLE"
    bevel.harden_normals = True
    normal = obj.modifiers.new("R4_weighted_normals_" + obj.name[-20:], "WEIGHTED_NORMAL")
    normal.keep_sharp = True

def link_to_collection(obj, collection):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)

def add_box(collection, name, center, dims, material, bevel_width=0.0, rotation=(0.0, 0.0, 0.0)):
    dx, dy, dz = dims
    verts = [
        (-dx/2, -dy/2, -dz/2), ( dx/2, -dy/2, -dz/2),
        ( dx/2,  dy/2, -dz/2), (-dx/2,  dy/2, -dz/2),
        (-dx/2, -dy/2,  dz/2), ( dx/2, -dy/2,  dz/2),
        ( dx/2,  dy/2,  dz/2), (-dx/2,  dy/2,  dz/2),
    ]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
        (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = center
    obj.rotation_euler = rotation
    assign_material(obj, material)
    if bevel_width:
        add_bevel(obj, bevel_width, 5)
    return obj

def add_cylinder(collection, name, center, radius, depth, material, vertices=48, bevel_width=0.0015):
    verts = []
    faces = []
    for z in (-depth * 0.5, depth * 0.5):
        for i in range(vertices):
            a = 2.0 * math.pi * i / vertices
            verts.append((radius * math.cos(a), radius * math.sin(a), z))
    faces.append(tuple(reversed(range(vertices))))
    faces.append(tuple(range(vertices, vertices * 2)))
    for i in range(vertices):
        j = (i + 1) % vertices
        faces.append((i, j, j + vertices, i + vertices))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = center
    obj.rotation_euler = (0.0, math.pi / 2.0, 0.0)
    assign_material(obj, material)
    for poly in obj.data.polygons:
        if len(poly.vertices) == 4:
            poly.use_smooth = True
    if bevel_width:
        add_bevel(obj, bevel_width, 3)
    return obj

def add_text(collection, name, body, center, size, material, font):
    curve = bpy.data.curves.new(name + "_Curve", "FONT")
    curve.body = body
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.space_character = 1.0
    curve.space_line = 1.0
    curve.extrude = 0.00015
    curve.bevel_depth = 0.0001
    curve.bevel_resolution = 2
    if font:
        curve.font = font
    obj = bpy.data.objects.new(name, curve)
    collection.objects.link(obj)
    obj.location = center
    # Text local X -> world Y, local Y -> world Z, normal -> world +X.
    obj.rotation_euler = (math.pi / 2.0, 0.0, math.pi / 2.0)
    obj.data.materials.append(bpy.data.materials[material])
    return obj

def remove_object(name):
    obj = bpy.data.objects.get(name)
    if obj is not None:
        bpy.data.objects.remove(obj, do_unlink=True)

def resize_existing(name, center, dims, material=None, bevel_width=0.0):
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise RuntimeError("Required object missing: " + name)
    set_world_bounds(obj, center, dims)
    if material:
        assign_material(obj, material)
    if bevel_width:
        add_bevel(obj, bevel_width, 5)
    return obj

def set_screw(obj, center):
    set_world_bounds(obj, center, (0.004, 0.009, 0.009))
    assign_material(obj, "silver_dark")
    add_bevel(obj, 0.0012, 3)

def add_screen_label(collection, side, center_y, label_center_z, font):
    add_box(collection, "T41_R4_" + side + "_screen_label_outer",
            (-4.654, center_y, label_center_z), (0.014, 0.258, 0.071),
            "silver_dark", 0.006)
    add_box(collection, "T41_R4_" + side + "_screen_label_inner",
            (-4.638, center_y, label_center_z), (0.008, 0.244, 0.057),
            "black", 0.006)
    add_text(collection, "T41_R4_" + side + "_screen_label_left", "临时",
             (-4.629, center_y - 0.060, label_center_z), 0.021, "white_highlight", font)
    add_text(collection, "T41_R4_" + side + "_screen_label_right", "车牌",
             (-4.629, center_y + 0.060, label_center_z), 0.021, "white_highlight", font)
    # Three small upward chevrons, matching the printed badge in photo 10.
    for i, dz in enumerate((-0.010, 0.0, 0.010), 1):
        z = label_center_z + dz
        add_box(collection, "T41_R4_" + side + "_label_chevron_%d_a" % i,
                (-4.628, center_y - 0.006, z), (0.0025, 0.018, 0.0032),
                "white_highlight", 0.0012, (math.radians(-42), 0.0, 0.0))
        add_box(collection, "T41_R4_" + side + "_label_chevron_%d_b" % i,
                (-4.628, center_y + 0.006, z), (0.0025, 0.018, 0.0032),
                "white_highlight", 0.0012, (math.radians(42), 0.0, 0.0))

def rebuild_workstation(collection, side, center_y, center_z, font):
    # The source photo shows a shallow, rounded dark-grey assembly with three
    # distinct functional zones, not one deep square black block.
    add_box(collection, "T41_R4_" + side + "_workstation_outer_trim",
            (-4.653, center_y, center_z), (0.014, 0.500, 0.370),
            "silver_dark", 0.006)
    resize_existing(PREFIX + side + "_workstation_panel",
                    (-4.635, center_y, center_z), (0.028, 0.470, 0.340),
                    "white_panel", 0.012)

    card_y = center_y - 0.145
    etc_y = center_y - 0.005
    qr_y = center_y + 0.125

    resize_existing(PREFIX + side + "_workstation_card_area",
                    (-4.615, card_y, center_z), (0.012, 0.180, 0.280),
                    "white_highlight", 0.010)
    resize_existing(PREFIX + side + "_workstation_etc_area",
                    (-4.615, etc_y, center_z), (0.012, 0.085, 0.280),
                    "black", 0.008)
    resize_existing(PREFIX + side + "_workstation_qr_area",
                    (-4.615, qr_y, center_z), (0.012, 0.140, 0.280),
                    "white_highlight", 0.010)

    # Yellow card guide and the narrow black insertion aperture.
    resize_existing(PREFIX + side + "_workstation_card_slot_frame",
                    (-4.601, card_y, center_z + 0.045), (0.012, 0.138, 0.078),
                    "yellow", 0.007)
    resize_existing(PREFIX + side + "_workstation_card_slot",
                    (-4.592, card_y, center_z + 0.045), (0.004, 0.108, 0.018),
                    "slot_black", 0.002)

    # Replace the square ETC block with a narrow vertical reader, circular
    # contactless target and a small inset status display.
    remove_object(PREFIX + side + "_workstation_etc_reader")
    remove_object(PREFIX + side + "_workstation_etc_reader_inner")
    add_box(collection, "T41_R4_" + side + "_etc_reader_housing",
            (-4.600, etc_y, center_z), (0.012, 0.074, 0.245),
            "black", 0.007)
    add_cylinder(collection, "T41_R4_" + side + "_etc_sensor_outer",
                 (-4.589, etc_y, center_z + 0.060), 0.028, 0.006,
                 "silver_dark", 48, 0.0012)
    add_cylinder(collection, "T41_R4_" + side + "_etc_sensor_inner",
                 (-4.585, etc_y, center_z + 0.060), 0.019, 0.004,
                 "black", 48, 0.0008)
    add_cylinder(collection, "T41_R4_" + side + "_etc_sensor_lens",
                 (-4.582, etc_y, center_z + 0.060), 0.009, 0.002,
                 "screen_glass", 48, 0.0005)
    add_box(collection, "T41_R4_" + side + "_etc_display_bezel",
            (-4.588, etc_y, center_z - 0.075), (0.008, 0.052, 0.064),
            "silver_dark", 0.004)
    add_box(collection, "T41_R4_" + side + "_etc_display_glass",
            (-4.583, etc_y, center_z - 0.075), (0.004, 0.042, 0.052),
            "screen_glass", 0.003)

    # QR code remains the photo-derived texture, now fitted into a shallow,
    # framed white module with readable margin around it.
    add_box(collection, "T41_R4_" + side + "_qr_code_frame",
            (-4.600, qr_y, center_z + 0.035), (0.008, 0.124, 0.124),
            "silver_dark", 0.004)
    resize_existing(PREFIX + side + "_workstation_qr_code",
                    (-4.590, qr_y, center_z + 0.035), (0.0, 0.112, 0.112))
    resize_existing(PREFIX + side + "_workstation_qr_title",
                    (-4.590, qr_y, center_z + 0.118), (0.0, 0.118, 0.022))
    resize_existing(PREFIX + side + "_workstation_qr_footer",
                    (-4.590, qr_y, center_z - 0.112), (0.0, 0.118, 0.022))

    # The left white module has a small circular control/indicator beneath the
    # card slot. Use concentric round geometry rather than a square button.
    remove_object(PREFIX + side + "_workstation_help_button")
    add_cylinder(collection, "T41_R4_" + side + "_card_indicator_outer",
                 (-4.590, card_y, center_z - 0.092), 0.018, 0.006,
                 "silver_dark", 40, 0.001)
    add_cylinder(collection, "T41_R4_" + side + "_card_indicator_inner",
                 (-4.586, card_y, center_z - 0.092), 0.010, 0.004,
                 "white_highlight", 40, 0.0008)

    # A real vertical 投卡 label is visible at the left edge of the card bay.
    remove_object(PREFIX + side + "_workstation_card_text")
    add_box(collection, "T41_R4_" + side + "_card_instruction_strip",
            (-4.600, center_y - 0.225, center_z), (0.006, 0.028, 0.235),
            "black", 0.004)
    add_text(collection, "T41_R4_" + side + "_card_instruction_text", "投\n卡",
             (-4.594, center_y - 0.225, center_z), 0.028, "white_highlight", font)

    # Retain the existing photo-derived ETC/help captions but seat them close
    # to the front face and within the new module proportions.
    etc_label = bpy.data.objects.get(PREFIX + side + "_workstation_etc_label")
    if etc_label:
        set_world_bounds(etc_label, (-4.590, etc_y, center_z - 0.118), (0.0, 0.072, 0.020))
    help_text = bpy.data.objects.get(PREFIX + side + "_workstation_help_text")
    if help_text:
        set_world_bounds(help_text, (-4.590, card_y, center_z - 0.133), (0.0, 0.080, 0.018))

    # Move the four small fasteners to the rounded assembly corners.
    screw_names = [
        "T41_R2_" + side + "_workstation_screw_01",
        "T41_R2_" + side + "_workstation_screw_02",
        "T41_R2_" + side + "_workstation_screw_03",
        "T41_R2_" + side + "_workstation_screw_04",
    ]
    screw_centers = [
        (-4.590, center_y - 0.218, center_z + 0.145),
        (-4.590, center_y + 0.218, center_z + 0.145),
        (-4.590, center_y - 0.218, center_z - 0.145),
        (-4.590, center_y + 0.218, center_z - 0.145),
    ]
    for name, pos in zip(screw_names, screw_centers):
        obj = bpy.data.objects.get(name)
        if obj:
            set_screw(obj, pos)

    # Small bevels on the existing card slot and QR backing make the separate
    # modules read as manufactured parts rather than intersecting cubes.
    for name in [
        PREFIX + side + "_workstation_card_slot_frame",
        PREFIX + side + "_workstation_card_slot",
    ]:
        obj = bpy.data.objects.get(name)
        if obj:
            add_bevel(obj, 0.003, 3)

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
    data = bpy.data.cameras.new("T41_R4_AUDIT_CAMERA")
    obj = bpy.data.objects.new("T41_R4_AUDIT_CAMERA", data)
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
if not os.path.isfile(INPUT_BLEND) or sha256_file(INPUT_BLEND).lower() != INPUT_SHA256:
    raise RuntimeError("R3 input missing or SHA-256 mismatch; refusing to proceed.")
if not os.path.isfile(PHOTO) or sha256_file(PHOTO).lower() != PHOTO_SHA256:
    raise RuntimeError("Photo 10 missing or SHA-256 mismatch.")
if bpy.data.filepath and os.path.abspath(bpy.data.filepath).lower() != os.path.abspath(INPUT_BLEND).lower():
    raise RuntimeError("Loaded file is not the specified R3 input.")
if os.path.exists(OUTPUT_BLEND):
    raise RuntimeError("R4 output already exists; refusing to overwrite.")

scene = bpy.context.scene
collection = bpy.data.collections.get(TARGET_COLLECTION)
if collection is None:
    raise RuntimeError("Target collection not found.")
target_before = list(collection.objects)
target_mesh_before = [o for o in target_before if o.type == "MESH"]
if len(target_mesh_before) != 98:
    raise RuntimeError("Expected 98 R3 target meshes, found %d" % len(target_mesh_before))

non_target_signature_before = {
    o.name: tuple(round(v, 6) for row in o.matrix_world for v in row)
    for o in scene.objects if o not in target_before
}
scene_counts_before = {
    "objects": len(scene.objects),
    "meshes": sum(o.type == "MESH" for o in scene.objects),
    "materials": len(bpy.data.materials),
}
os.makedirs(os.path.dirname(OUTPUT_BLEND), exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)

# Chinese font is used only for legible labels already present in photo 10.
font_path = r"C:\Windows\Fonts\simhei.ttf"
font = None
if os.path.isfile(font_path):
    try:
        font = bpy.data.fonts.load(font_path, check_existing=True)
    except Exception:
        font = None

# 1) Correct the front-panel proportions and the narrow white right column.
resize_existing(PREFIX + "front_main_panel",
                (-4.6703, -7.2458, 1.385), (0.045, 0.660, 1.920),
                "white_panel", 0.012)
resize_existing(PREFIX + "front_panel_lower",
                (-4.6443, -7.2458, 0.425), (0.025, 0.660, 0.220),
                "silver_dark", 0.010)
resize_existing(PREFIX + "right_column_panel",
                (-4.6523, -6.7958, 1.390), (0.035, 0.240, 1.830),
                "white_shell", 0.012)

# Keep the existing access hatch on the right column, centered on the narrowed
# panel instead of allowing it to drift into the main operation fascia.
hatch = bpy.data.objects.get(PREFIX + "right_access_hatch")
if hatch:
    old_c, old_d = center_dims(hatch)
    set_world_bounds(hatch, (old_c[0], -6.7958, old_c[2]), (old_d[0], min(old_d[1], 0.155), old_d[2]))

# 2) Resize and reposition the photo-derived brand decal and the two vent fields.
brand = bpy.data.objects.get("T41_R3_front_brand_photo_decal")
if brand:
    set_world_bounds(brand, (-4.6178, -6.7958, 2.100), (0.0, 0.180, 0.190))
for name, zc in [
    ("T41_R3_front_chevrons_upper", 1.830),
    ("T41_R3_front_chevrons_lower", 1.480),
]:
    obj = bpy.data.objects.get(name)
    if obj:
        set_world_bounds(obj, (-4.6163, -6.7958, zc), (0.004, 0.120, 0.068))
        add_bevel(obj, 0.0012, 3)

# 3) Rebuild both screens with a thin metallic surround, rounded dark bezel,
#    recessed glass, and the real "临时车牌" plaque shown in the reference photo.
screen_centers = {"upper": 2.038, "lower": 1.214}
for side, zc in screen_centers.items():
    cy = -7.2458
    add_box(collection, "T41_R4_" + side + "_screen_outer_trim",
            (-4.653, cy, zc), (0.014, 0.450, 0.350),
            "silver_dark", 0.006)
    resize_existing(PREFIX + side + "_screen_bezel",
                    (-4.635, cy, zc), (0.028, 0.430, 0.330),
                    "screen_bezel", 0.012)
    resize_existing(PREFIX + side + "_screen_glass",
                    (-4.614, cy, zc), (0.008, 0.370, 0.270),
                    "screen_glass", 0.006)
    resize_existing(PREFIX + side + "_screen_ui",
                    (-4.609, cy, zc), (0.0, 0.350, 0.250))
    led = bpy.data.objects.get(PREFIX + side + "_screen_status_led")
    if led:
        set_world_bounds(led, (-4.607, cy + 0.172, zc - 0.135), (0.006, 0.012, 0.012))
    for i in range(1, 5):
        remove_object("T41_R2_" + side + "_screen_screw_%02d" % i)
    add_screen_label(collection, side, cy, zc - 0.212, font)
    for name in [
        PREFIX + side + "_screen_bezel",
        PREFIX + side + "_screen_glass",
    ]:
        obj = bpy.data.objects.get(name)
        if obj:
            add_bevel(obj, 0.006, 5)

# 4) Rebuild the paired function panels to match the photo's left card slot,
#    narrow central reader, and right QR module.
rebuild_workstation(collection, "upper", -7.2458, 1.636, font)
rebuild_workstation(collection, "lower", -7.2458, 0.821, font)

# 5) Resize the camera housing and replace its over-large square lens with a
#    compact circular optical assembly like the one visible in photo 10.
camera_housing = bpy.data.objects.get(PREFIX + "camera_housing")
if camera_housing:
    resize_existing(PREFIX + "camera_housing",
                    (-4.646, -7.2458, 2.340), (0.045, 0.145, 0.065),
                    "silver_dark", 0.012)
remove_object(PREFIX + "camera_lens")
add_cylinder(collection, "T41_R4_camera_lens_outer",
             (-4.619, -7.2458, 2.340), 0.025, 0.006,
             "silver_dark", 48, 0.001)
add_cylinder(collection, "T41_R4_camera_lens_inner",
             (-4.615, -7.2458, 2.340), 0.017, 0.004,
             "black", 48, 0.0008)
add_cylinder(collection, "T41_R4_camera_lens_glass",
             (-4.612, -7.2458, 2.340), 0.010, 0.002,
             "screen_glass", 48, 0.0005)

# 6) The warning beacon in the reference is a round red tower, not a square
#    prism. Keep its existing location and replace only its geometry.
beacon = bpy.data.objects.get(PREFIX + "beacon")
beacon_base = bpy.data.objects.get(PREFIX + "beacon_base")
if beacon is None or beacon_base is None:
    raise RuntimeError("Beacon or beacon base missing.")
beacon_c, beacon_d = center_dims(beacon)
beacon_base_c, _ = center_dims(beacon_base)
remove_object(PREFIX + "beacon")
add_cylinder(collection, "T41_R4_round_red_beacon",
             (beacon_c[0], beacon_c[1], beacon_base_c[2] + 0.025 + 0.080),
             0.043, 0.160, "red", 64, 0.004)
add_bevel(beacon_base, 0.006, 4)

# 7) Small manufactured edge breaks on the main shell and lower plinth.
for name, width in [
    (PREFIX + "cabinet_shell", 0.008),
    (PREFIX + "top_white_cap", 0.010),
    (PREFIX + "black_base", 0.018),
]:
    obj = bpy.data.objects.get(name)
    if obj:
        add_bevel(obj, width, 3)

bpy.context.view_layer.update()
target_after = list(collection.objects)
target_mesh_after = [o for o in target_after if o.type == "MESH"]
if len(target_mesh_after) <= len(target_mesh_before):
    raise RuntimeError("R4 did not add the expected functional detail geometry.")

non_target_signature_after = {
    o.name: tuple(round(v, 6) for row in o.matrix_world for v in row)
    for o in scene.objects if o.name in non_target_signature_before
}
if non_target_signature_before != non_target_signature_after:
    raise RuntimeError("A non-target scene object transform changed.")
if sha256_file(INPUT_BLEND).lower() != INPUT_SHA256:
    raise RuntimeError("R3 input changed during R4 processing.")

target_points = [
    o.matrix_world @ Vector(c)
    for o in target_mesh_after
    for c in o.bound_box
]
target_bounds = [[min(p[i] for p in target_points), max(p[i] for p in target_points)] for i in range(3)]
target_center = Vector([(a[0] + a[1]) * 0.5 for a in target_bounds])

temp_collection = bpy.data.collections.new("T41_R4_TEMP_RENDER")
scene.collection.children.link(temp_collection)
camera = add_camera(temp_collection)
add_area_light(temp_collection, "T41_R4_KEY", target_center + Vector((3.8, -3.0, 3.4)), target_center, 1050, 3.0)
add_area_light(temp_collection, "T41_R4_FILL", target_center + Vector((2.5, 3.5, 1.4)), target_center, 650, 3.0)
add_area_light(temp_collection, "T41_R4_RIM", target_center + Vector((-2.8, 0.0, 2.8)), target_center, 700, 2.5)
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

temporary_world = bpy.data.worlds.new("T41_R4_TEMP_WORLD")
temporary_world.use_nodes = True
bg = temporary_world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.13, 0.15, 0.18, 1.0)
    bg.inputs["Strength"].default_value = 0.7

try:
    scene.world = temporary_world
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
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

    render_view(scene, camera, "01_front_overview.png",
                target_center + Vector((4.8, 0.0, 0.0)), target_center, 2.85)
    front_focus = Vector((target_center.x, -7.2458, 1.45))
    render_view(scene, camera, "02_front_function_detail.png",
                front_focus + Vector((3.6, 0.0, 0.0)), front_focus, 1.55)
    render_view(scene, camera, "03_front_right_column.png",
                Vector((target_center.x + 3.8, -6.7958, 1.55)),
                Vector((target_center.x, -6.7958, 1.55)), 1.55)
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
    if font:
        bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND)

if sha256_file(INPUT_BLEND).lower() != INPUT_SHA256:
    raise RuntimeError("R3 input changed after R4 save.")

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
    "batch": "T41_white_terminal_geometry_r4",
    "blender_version": bpy.app.version_string,
    "input_blend": INPUT_BLEND,
    "input_sha256": INPUT_SHA256,
    "input_unchanged": True,
    "output_blend": OUTPUT_BLEND,
    "output_bytes": os.path.getsize(OUTPUT_BLEND),
    "output_sha256": sha256_file(OUTPUT_BLEND),
    "source_photo": PHOTO,
    "source_photo_sha256": PHOTO_SHA256,
    "scene_counts_before": scene_counts_before,
    "scene_objects_after": len(scene.objects),
    "scene_meshes_after": sum(o.type == "MESH" for o in scene.objects),
    "target_meshes_before": len(target_mesh_before),
    "target_meshes_after": len(target_mesh_after),
    "front_panel": {
        "main_panel_width": 0.660,
        "right_column_width": 0.240,
        "operation_panel_dimensions": [0.028, 0.470, 0.340],
        "screen_bezel_dimensions": [0.028, 0.430, 0.330],
        "screens_shifted_to_photo_positions": True,
        "screen_label_text": "临时车牌",
        "screen_labels": 2,
        "card_instruction_text": "投卡",
        "vertical_card_instruction_labels": 2,
    },
    "function_modules": {
        "workstations": 2,
        "card_slot_guides": 2,
        "narrow_vertical_etc_readers": 2,
        "round_etc_sensor_assemblies": 2,
        "framed_qr_modules": 2,
        "round_card_indicators": 2,
    },
    "camera": "reduced silver housing with concentric round lens",
    "beacon": "round red cylinder",
    "non_target_object_transforms_unchanged": non_target_signature_before == non_target_signature_after,
    "r3_input_unchanged": True,
    "geometry_1to1_accepted": False,
    "final_material_lighting_polish": False,
    "render_files": render_files,
}
report_path = os.path.join(RENDER_DIR, "T41_geometry_r4_audit.json")
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print("T41_R4_COMPLETE")
print("OUTPUT_BLEND", OUTPUT_BLEND)
print("OUTPUT_SHA256", report["output_sha256"])
print("TARGET_MESHES", len(target_mesh_after))
print("SCREEN_LABELS", report["front_panel"]["screen_labels"])
print("FUNCTION_MODULES", json.dumps(report["function_modules"], ensure_ascii=False))
print("NON_TARGET_TRANSFORMS_UNCHANGED", report["non_target_object_transforms_unchanged"])
print("INPUT_R3_UNCHANGED", report["r3_input_unchanged"])
print("RENDERS", len(render_files))
