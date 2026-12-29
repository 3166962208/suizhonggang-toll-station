import bpy
import os
import json
import hashlib
import struct
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
SRC = os.path.join(ROOT, "models", "T41_white_terminal_standalone_A01_r05.blend")
DST = os.path.join(ROOT, "models", "T41_white_terminal_standalone_A01_r06.blend")
REPORT = os.path.join(ROOT, "reports", "T41_A01_r06_studio.json")
EXPECTED_SRC_SHA = "ec86f371581e8a9763e487c01d35a1d1de9d9318eeff9c7512efacf2e0db6a55"

def file_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def asset_geometry_sha():
    h = hashlib.sha256()
    asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
    assert asset is not None
    for obj in sorted(asset.objects, key=lambda item: item.name):
        if obj.type != "MESH":
            continue
        h.update(obj.name.encode("utf-8"))
        for vertex in obj.data.vertices:
            h.update(struct.pack("<3f", *vertex.co))
        for poly in obj.data.polygons:
            h.update(struct.pack("<I", len(poly.vertices)))
            for index in poly.vertices:
                h.update(struct.pack("<I", index))
    return h.hexdigest()

assert os.path.normcase(os.path.normpath(bpy.data.filepath)) == os.path.normcase(os.path.normpath(SRC))
source_sha = file_sha(SRC)
assert source_sha == EXPECTED_SRC_SHA, (source_sha, EXPECTED_SRC_SHA)

scene = bpy.context.scene
asset_sha_before = asset_geometry_sha()
shell = bpy.data.objects["T41_WHITE_01_cabinet_shell"]
shell_dims_before = [round(float(value), 6) for value in shell.dimensions]

# Final satin white powder-coat: neutral cool white with restrained micrograin.
material = shell.data.materials[0]
assert material is not None and material.name == "T41_A01_White_PowderCoat_Final"
nodes = material.node_tree.nodes
principled = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
principled.inputs["Base Color"].default_value = (0.80, 0.82, 0.83, 1.0)
principled.inputs["Metallic"].default_value = 0.0
principled.inputs["Roughness"].default_value = 0.37
principled.inputs["IOR"].default_value = 1.47
if principled.inputs.get("Coat Weight"):
    principled.inputs["Coat Weight"].default_value = 0.08
if principled.inputs.get("Coat Roughness"):
    principled.inputs["Coat Roughness"].default_value = 0.30

noise = next(node for node in nodes if node.type == "TEX_NOISE")
noise.inputs["Scale"].default_value = 360.0
noise.inputs["Detail"].default_value = 2.0
bump = next(node for node in nodes if node.type == "BUMP")
bump.inputs["Strength"].default_value = 0.07
bump.inputs["Distance"].default_value = 0.00005
roughness_map = next(node for node in nodes if node.type == "MAP_RANGE")
roughness_map.inputs["To Min"].default_value = 0.34
roughness_map.inputs["To Max"].default_value = 0.40

# Balanced studio lighting to retain white-surface edge definition.
light_settings = {
    "A01_Key_Softbox": {"energy": 720.0, "color": (1.0, 0.96, 0.91)},
    "A01_Fill_Softbox": {"energy": 480.0, "color": (0.88, 0.92, 1.0)},
    "A01_Rim_Softbox": {"energy": 850.0, "color": (1.0, 1.0, 1.0)},
    "A01_Top_Softbox": {"energy": 280.0, "color": (1.0, 1.0, 1.0)},
}
for name, settings in light_settings.items():
    light = bpy.data.objects[name].data
    light.energy = settings["energy"]
    light.color = settings["color"]

floor = bpy.data.objects["A01_Studio_Floor"]
floor_material = floor.data.materials[0]
floor_bsdf = floor_material.node_tree.nodes.get("Principled BSDF")
floor_bsdf.inputs["Base Color"].default_value = (0.10, 0.11, 0.12, 1.0)
floor_bsdf.inputs["Roughness"].default_value = 0.88

world_bg = scene.world.node_tree.nodes.get("Background")
world_bg.inputs["Color"].default_value = (0.12, 0.13, 0.15, 1.0)
world_bg.inputs["Strength"].default_value = 0.20
scene.view_settings.exposure = -0.40
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"

# Correct the macro view to show the upper outer-shell corner, not the screen assembly.
macro = bpy.data.objects["A01_Camera_Shell_Corner_Macro"]
macro.location = (0.90, -1.00, 2.34)
macro.rotation_euler = (Vector((0.335, -0.435, 2.035)) - macro.location).to_track_quat("-Z", "Y").to_euler()
macro.data.lens = 70
macro.data.dof.use_dof = False

# High-quality Cycles delivery settings; each view is rendered as a separate job.
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.render.resolution_x = 1440
scene.render.resolution_y = 1800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.compression = 18

asset_sha_after = asset_geometry_sha()
assert asset_sha_before == asset_sha_after, "A01 studio update changed asset mesh geometry"
assert [round(float(value), 6) for value in shell.dimensions] == shell_dims_before

os.makedirs(os.path.dirname(DST), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=DST)
output_sha = file_sha(DST)

report = {
    "status": "PASS_A01_R06_STUDIO_MODEL_SAVED_RENDER_PENDING",
    "source_model": SRC,
    "source_sha256": source_sha,
    "output_model": DST,
    "output_sha256": output_sha,
    "output_bytes": os.path.getsize(DST),
    "blender": bpy.app.version_string,
    "asset_objects": len(bpy.data.collections["T41_WHITE_TERMINAL_ASSET"].objects),
    "asset_mesh_geometry_sha256_before": asset_sha_before,
    "asset_mesh_geometry_sha256_after": asset_sha_after,
    "asset_mesh_geometry_unchanged": True,
    "shell_dimensions_m": shell_dims_before,
    "material": {
        "name": material.name,
        "base_color_linear": [0.80, 0.82, 0.83],
        "metallic": 0.0,
        "roughness_range": [0.34, 0.40],
        "ior": 1.47,
        "coat_weight": 0.08,
        "coat_roughness": 0.30,
        "procedural_micrograin": {"noise_scale": 360, "bump_strength": 0.07, "bump_distance_m": 0.00005},
    },
    "studio": {
        "lights_w": {name: value["energy"] for name, value in light_settings.items()},
        "world_color": [0.12, 0.13, 0.15],
        "world_strength": 0.20,
        "floor_color": [0.10, 0.11, 0.12],
        "exposure": -0.40,
        "color_management": "AgX / Medium High Contrast",
    },
    "render": {"engine": "CYCLES", "device": "GPU", "samples": 128, "denoising": True, "resolution": [1440, 1800]},
    "macro_camera": {
        "name": macro.name,
        "location": [round(float(v), 5) for v in macro.location],
        "target": [0.335, -0.435, 2.035],
        "lens_mm": macro.data.lens,
        "intent": "upper marking-side/front outer-shell corner and top-cap interface",
    },
    "scope": {"external_only": True, "internal_parts_created": False, "paid_assets_used": False, "A02_started": False},
}
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
with open(REPORT, "w", encoding="utf-8") as handle:
    json.dump(report, handle, ensure_ascii=False, indent=2)
print("A01_R06_SAVED", json.dumps({
    "output": DST,
    "bytes": os.path.getsize(DST),
    "sha256": output_sha,
    "asset_geometry_unchanged": asset_sha_before == asset_sha_after,
    "samples": scene.cycles.samples,
    "macro_camera": report["macro_camera"],
    "report": REPORT,
}, ensure_ascii=False))
