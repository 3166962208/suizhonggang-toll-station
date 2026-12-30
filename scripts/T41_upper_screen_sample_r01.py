import bpy
import os
import json
import hashlib
from array import array
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
INPUT = os.path.join(ROOT, "models", "T41_white_terminal_standalone_A01_r06.blend")
OUTPUT = os.path.join(ROOT, "models", "T41_upper_screen_sample_r01.blend")
REPORT = os.path.join(ROOT, "reports", "T41_upper_screen_sample_r01_build.json")
EXPECTED_INPUT_SHA256 = "3447093c8e4090481cf6b4f59b88366ea3613511fe03e7cca71d0faf3b18a57b"

TARGETS = {
    "T41_R7_upper_screen_surround",
    "T41_R7_upper_screen_bezel",
    "T41_R7_upper_screen_glass",
    "T41_WHITE_01_upper_screen_ui",
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def mesh_signature(obj):
    payload = {
        "name": obj.name,
        "matrix": [[round(float(v), 8) for v in row] for row in obj.matrix_world],
        "verts": [[round(float(c), 8) for c in v.co] for v in obj.data.vertices],
        "faces": [list(p.vertices) for p in obj.data.polygons],
        "materials": [m.name if m else None for m in obj.data.materials],
    }
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode("utf-8")).hexdigest()

def world_bounds(obj):
    coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return [[round(min(v[i] for v in coords), 6), round(max(v[i] for v in coords), 6)] for i in range(3)]

def remap_world_axis(obj, axis, new_min, new_max):
    mw = obj.matrix_world.copy()
    inv = mw.inverted()
    coords = [mw @ v.co for v in obj.data.vertices]
    old_min = min(v[axis] for v in coords)
    old_max = max(v[axis] for v in coords)
    if abs(old_max - old_min) < 1e-9:
        raise RuntimeError("Cannot remap zero-width axis: " + obj.name)
    scale = (new_max - new_min) / (old_max - old_min)
    for vertex, world_co in zip(obj.data.vertices, coords):
        world_co[axis] = new_min + (world_co[axis] - old_min) * scale
        vertex.co = inv @ world_co
    obj.data.update()

def assign_single_material(obj, material):
    obj.data.materials.clear()
    obj.data.materials.append(material)

def make_polymer(name, base_color, rough_min, rough_max, noise_scale, bump_distance, coat_weight):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (620, 40)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (360, 40)
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = (rough_min + rough_max) * 0.5
    bsdf.inputs["IOR"].default_value = 1.46
    bsdf.inputs["Coat Weight"].default_value = coat_weight
    bsdf.inputs["Coat Roughness"].default_value = 0.28
    bsdf.inputs["Specular IOR Level"].default_value = 0.45

    texcoord = nodes.new("ShaderNodeTexCoord")
    texcoord.location = (-800, 80)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-580, 80)
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 2.0
    noise.inputs["Roughness"].default_value = 0.62

    bump = nodes.new("ShaderNodeBump")
    bump.location = (100, -180)
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = bump_distance

    rough = nodes.new("ShaderNodeMapRange")
    rough.location = (-120, 180)
    rough.inputs["From Min"].default_value = 0.15
    rough.inputs["From Max"].default_value = 0.85
    rough.inputs["To Min"].default_value = rough_min
    rough.inputs["To Max"].default_value = rough_max
    rough.clamp = True

    links.new(texcoord.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(noise.outputs["Fac"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_glass(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.055
    bsdf.inputs["IOR"].default_value = 1.49
    bsdf.inputs["Transmission Weight"].default_value = 0.96
    bsdf.inputs["Coat Weight"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.5
    links = mat.node_tree.links
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_ui_material(name, image):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Specular IOR Level"].default_value = 0.08
    bsdf.inputs["Emission Strength"].default_value = 0.42
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Linear"
    tex.extension = "CLIP"
    links = mat.node_tree.links
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_area_light(collection, name, location, target, power, size_x, size_y):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.energy = power
    data.size = size_x
    data.size_y = size_y
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = Vector(location)
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj

def make_camera(collection, name, location, target, lens):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.clip_start = 0.05
    data.clip_end = 100.0
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = Vector(location)
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    data.dof.use_dof = False
    return obj

assert os.path.isfile(INPUT), INPUT
input_sha = sha256(INPUT)
assert input_sha == EXPECTED_INPUT_SHA256, {"expected": EXPECTED_INPUT_SHA256, "actual": input_sha}

if bpy.data.filepath != INPUT:
    bpy.ops.wm.open_mainfile(filepath=INPUT)

for name in TARGETS:
    obj = bpy.data.objects.get(name)
    assert obj is not None and obj.type == "MESH", "Missing screen target: " + name
    # Isolate target mesh datablocks so no lower-screen or other object can be altered.
    obj.data = obj.data.copy()

asset_collection = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
assert asset_collection is not None
non_target_before = {
    obj.name: mesh_signature(obj)
    for obj in asset_collection.all_objects
    if obj.type == "MESH" and obj.name not in TARGETS
}
before = {name: world_bounds(bpy.data.objects[name]) for name in sorted(TARGETS)}

# Photo-proportioned outer surround, bezel, cover glass and active display.
# Y is the screen width axis; Z is its height axis; X faces the front camera.
remap_world_axis(bpy.data.objects["T41_R7_upper_screen_surround"], 2, 1.540, 1.910)
remap_world_axis(bpy.data.objects["T41_R7_upper_screen_bezel"], 2, 1.555, 1.895)
remap_world_axis(bpy.data.objects["T41_R7_upper_screen_glass"], 0, 0.423, 0.426)
remap_world_axis(bpy.data.objects["T41_R7_upper_screen_glass"], 2, 1.590, 1.860)
remap_world_axis(bpy.data.objects["T41_WHITE_01_upper_screen_ui"], 1, -0.3338, 0.1062)
remap_world_axis(bpy.data.objects["T41_WHITE_01_upper_screen_ui"], 2, 1.60125, 1.84875)

# Preserve the existing embedded UI graphic, adding only background padding to match its
# native aspect to the photo-proportioned 16:9 display window without stretching text/icons.
source_image = bpy.data.images.get("Image_1")
assert source_image is not None and tuple(source_image.size) == (512, 256), "Unexpected source UI image"
src_w, src_h = map(int, source_image.size)
dst_h = 288
pad = (dst_h - src_h) // 2
src_pixels = array("f", [0.0]) * (src_w * src_h * 4)
source_image.pixels.foreach_get(src_pixels)
padded = bpy.data.images.new("T41_ScreenSample_UI_16x9", width=src_w, height=dst_h, alpha=True)
padded.colorspace_settings.name = source_image.colorspace_settings.name
dst_pixels = array("f", [0.0]) * (src_w * dst_h * 4)
row_len = src_w * 4
for y in range(dst_h):
    sy = min(src_h - 1, max(0, y - pad))
    dst_pixels[y * row_len:(y + 1) * row_len] = src_pixels[sy * row_len:(sy + 1) * row_len]
padded.pixels.foreach_set(dst_pixels)
padded.pack()

surround_mat = make_polymer(
    "T41_SCREEN_SAMPLE_Outer_Graphite_Polymer",
    (0.020, 0.024, 0.028), 0.31, 0.37, 2600.0, 0.000012, 0.07
)
bezel_mat = make_polymer(
    "T41_SCREEN_SAMPLE_Bezel_Satin_ABS",
    (0.006, 0.008, 0.011), 0.23, 0.29, 3200.0, 0.000010, 0.16
)
glass_mat = make_glass("T41_SCREEN_SAMPLE_Cover_Glass")
ui_mat = make_ui_material("T41_SCREEN_SAMPLE_LCD_UI", padded)

assign_single_material(bpy.data.objects["T41_R7_upper_screen_surround"], surround_mat)
assign_single_material(bpy.data.objects["T41_R7_upper_screen_bezel"], bezel_mat)
assign_single_material(bpy.data.objects["T41_R7_upper_screen_glass"], glass_mat)
assign_single_material(bpy.data.objects["T41_WHITE_01_upper_screen_ui"], ui_mat)

# Keep the existing lower screen and all other robot parts unchanged.
lights_collection = bpy.data.collections.get("T41_SCREEN_SAMPLE_LIGHTS")
if lights_collection is None:
    lights_collection = bpy.data.collections.new("T41_SCREEN_SAMPLE_LIGHTS")
    bpy.context.scene.collection.children.link(lights_collection)
for obj in bpy.data.objects:
    if obj.type == "LIGHT" and obj.name.startswith("A01_"):
        obj.hide_render = True

target = (0.42, -0.114, 1.72)
make_area_light(lights_collection, "T41_ScreenSample_Key_Softbox", (2.3, -1.35, 2.75), target, 430.0, 1.35, 2.0)
make_area_light(lights_collection, "T41_ScreenSample_Fill_Softbox", (2.1, 1.35, 1.65), target, 260.0, 1.6, 1.2)
make_area_light(lights_collection, "T41_ScreenSample_Rim_Strip", (-1.8, -0.45, 2.4), (0.0, 0.0, 1.2), 340.0, 0.35, 1.8)
make_area_light(lights_collection, "T41_ScreenSample_Glass_Reflection", (1.45, -0.78, 2.18), target, 95.0, 0.85, 0.24)

world = bpy.context.scene.world
if world is None:
    world = bpy.data.worlds.new("T41_ScreenSample_Studio_World")
    bpy.context.scene.world = world
world.use_nodes = True
background = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
if background is None:
    background = world.node_tree.nodes.new("ShaderNodeBackground")
background.inputs["Color"].default_value = (0.20, 0.22, 0.24, 1.0)
background.inputs["Strength"].default_value = 0.45

camera_collection = bpy.data.collections.get("T41_SCREEN_SAMPLE_CAMERAS")
if camera_collection is None:
    camera_collection = bpy.data.collections.new("T41_SCREEN_SAMPLE_CAMERAS")
    bpy.context.scene.collection.children.link(camera_collection)
full_camera = make_camera(
    camera_collection, "T41_ScreenSample_Front_Camera",
    (4.45, -0.18, 1.20), (0.0, 0.0, 1.17), 50.0
)
close_camera = make_camera(
    camera_collection, "T41_ScreenSample_Closeup_Camera",
    (1.70, -0.52, 1.91), (0.423, -0.114, 1.725), 70.0
)

scene = bpy.context.scene
scene.camera = full_camera
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.use_denoising = True
scene.cycles.samples = 64
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = -0.25
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False

# Verify that every non-target robot mesh has identical geometry, transforms and materials.
non_target_after = {
    obj.name: mesh_signature(obj)
    for obj in asset_collection.all_objects
    if obj.type == "MESH" and obj.name not in TARGETS
}
assert non_target_before == non_target_after, "A non-target robot mesh changed"

after = {name: world_bounds(bpy.data.objects[name]) for name in sorted(TARGETS)}
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)
output_sha = sha256(OUTPUT)

report = {
    "status": "BUILT_SCREEN_ONLY_SAMPLE",
    "date": "2026-12-30",
    "input_model": INPUT,
    "input_sha256": input_sha,
    "output_model": OUTPUT,
    "output_bytes": os.path.getsize(OUTPUT),
    "output_sha256": output_sha,
    "blender": bpy.app.version_string,
    "source_photo": os.path.join(ROOT, "_T40_source", "T40", "source", "user_photos", "02_白色自助缴费终端", "10_white_terminal_front.jpg"),
    "source_photo_resolution": [1280, 1707],
    "screen_objects_modified": sorted(TARGETS),
    "screen_bounds_before": before,
    "screen_bounds_after": after,
    "screen_materials": {
        "surround": {"name": surround_mat.name, "metallic": 0.0, "roughness_range": [0.31, 0.37], "micro_bump_distance_m": 0.000012},
        "bezel": {"name": bezel_mat.name, "metallic": 0.0, "roughness_range": [0.23, 0.29], "micro_bump_distance_m": 0.000010},
        "glass": {"name": glass_mat.name, "ior": 1.49, "roughness": 0.055, "transmission": 0.96, "thickness_m": 0.003},
        "display": {"name": ui_mat.name, "image": padded.name, "image_resolution": list(padded.size), "emission_strength": 0.42, "source_image": source_image.name},
    },
    "cameras": [
        {"name": full_camera.name, "location": [4.45, -0.18, 1.20], "lens_mm": 50},
        {"name": close_camera.name, "location": [1.70, -0.52, 1.91], "lens_mm": 70},
    ],
    "lighting": "four controlled product-photography area softboxes; previous A01 softboxes hidden in this sample only",
    "non_target_robot_meshes_unchanged": True,
    "non_target_mesh_count": len(non_target_after),
    "scope": {
        "upper_screen_only": True,
        "lower_screen_modified": False,
        "other_robot_parts_modified": False,
        "formal_A02_started": False,
        "A01_accepted": False,
        "paid_assets_used": False,
        "internal_parts_created": False,
        "R04_R05_R06_overwritten": False,
        "physical_1_to_1_verified": False,
    },
}
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print("SCREEN_SAMPLE_BUILD_DONE", json.dumps({
    "output": OUTPUT, "bytes": report["output_bytes"], "sha256": output_sha,
    "non_target_meshes_unchanged": report["non_target_robot_meshes_unchanged"],
    "screen_bounds_after": after, "report": REPORT
}, ensure_ascii=False))
