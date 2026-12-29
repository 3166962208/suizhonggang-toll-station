# T41 P05: photo-led correction of the marking-side lower protrusion and dark finishes.
# Input r01 is preserved; output is a new standalone r02 Blend.
import bpy
import os
import json
import hashlib
from pathlib import Path
from mathutils import Vector, Matrix

SOURCE = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend")
OUTPUT = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02.blend")
REPORT = Path("D:/software/blender/projects/reports/T41_P05_robot_marking_service_detail_r01.json")
EXPECTED_SOURCE_SHA256 = "2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076"

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

if not SOURCE.is_file():
    raise FileNotFoundError(str(SOURCE))
if OUTPUT.exists() or REPORT.exists():
    raise FileExistsError("Refusing to overwrite P05 output/report.")
source_hash_before = sha256_file(SOURCE)
if source_hash_before.lower() != EXPECTED_SOURCE_SHA256:
    raise RuntimeError("Input standalone r01 SHA-256 mismatch.")
if Path(bpy.data.filepath).resolve().as_posix().lower() != SOURCE.resolve().as_posix().lower():
    raise RuntimeError("Unexpected input Blend: " + bpy.data.filepath)

asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
root = bpy.data.objects.get("T41_WHITE_01_ROOT")
if asset is None or root is None:
    raise RuntimeError("Standalone robot collection/root is missing.")

# The source photo shows a compact dark protruding housing at the lower-right
# corner of the large marking-side grille, not a centered white sensor insert.
remove_names = [
    "T41_R5_marking_lower_inset",
    "T41_R7_marking_sensor_bezel",
    "T41_R7_marking_sensor_glass",
]
for name in remove_names:
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise RuntimeError("Expected photo-mismatched object is missing: " + name)
    bpy.data.objects.remove(obj, do_unlink=True)

# Create a small beveled dark housing attached to the lower-right of the grille.
# Coordinates are robot-local; side-marking face is on the negative-Y side.
cx, cy, cz = 0.160, -0.525, 1.470
sx, sy, sz = 0.110, 0.070, 0.120
hx, hy, hz = sx / 2, sy / 2, sz / 2
verts = [
    (cx-hx, cy-hy, cz-hz), (cx+hx, cy-hy, cz-hz),
    (cx+hx, cy+hy, cz-hz), (cx-hx, cy+hy, cz-hz),
    (cx-hx, cy-hy, cz+hz), (cx+hx, cy-hy, cz+hz),
    (cx+hx, cy+hy, cz+hz), (cx-hx, cy+hy, cz+hz),
]
faces = [
    (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
    (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
]
mesh = bpy.data.meshes.new("T41_R7_marking_lower_protrusion_mesh")
mesh.from_pydata(verts, [], faces)
mesh.update()
housing = bpy.data.objects.new("T41_R7_marking_lower_protrusion", mesh)
asset.objects.link(housing)
housing.parent = root
housing.matrix_world = Matrix.Identity(4)
housing.data.materials.append(bpy.data.materials['T41_PBR_Black_Polymer'])

# Dedicated dark material for the service access door. Do not darken all black
# payment modules: their original Black_Polymer material remains unchanged.
service_mat = bpy.data.materials.get("T41_PBR_ServiceDoor_DeepBlack")
if service_mat is None:
    service_mat = bpy.data.materials.new("T41_PBR_ServiceDoor_DeepBlack")
service_mat.diffuse_color = (0.004, 0.006, 0.008, 1.0)
service_mat.use_nodes = True
service_bsdf = service_mat.node_tree.nodes.get("Principled BSDF")
service_bsdf.inputs["Base Color"].default_value = (0.004, 0.006, 0.008, 1.0)
service_bsdf.inputs["Metallic"].default_value = 0.02
service_bsdf.inputs["Roughness"].default_value = 0.48
door = bpy.data.objects["T41_R5_service_dark_door"]
door.data.materials.clear()
door.data.materials.append(service_mat)

# The marking panel is the only user of this material. Neutralize its blue cast
# and reduce metallic response to match the charcoal finish in photo 13.
graphite = bpy.data.materials["T41_PBR_Graphite_SidePanel"]
graphite.diffuse_color = (0.045, 0.045, 0.045, 1.0)
graphite_bsdf = graphite.node_tree.nodes.get("Principled BSDF")
graphite_bsdf.inputs["Base Color"].default_value = (0.045, 0.045, 0.045, 1.0)
graphite_bsdf.inputs["Metallic"].default_value = 0.08
graphite_bsdf.inputs["Roughness"].default_value = 0.45

# The vertical blue service-side strip is visible in photo 12; raise its emission
# modestly so it reads as a lit strip rather than a painted blue line.
led = bpy.data.materials["T41_PBR_Blue_LED_Emissive"]
led_bsdf = led.node_tree.nodes.get("Principled BSDF")
led_bsdf.inputs["Emission Strength"].default_value = 3.5

# Soft edge treatment on the new housing; exporter/render evaluates modifiers.
bevel = housing.modifiers.new("T41_P05_soft_housing_edges", "BEVEL")
bevel.width = 0.007
bevel.segments = 3
bevel.profile = 0.5
bevel.limit_method = "ANGLE"
normal = housing.modifiers.new("T41_P05_weighted_normals", "WEIGHTED_NORMAL")
normal.keep_sharp = True

# Purge data blocks made unused by removing the incorrect lower inset assembly.
purged_total = 0
for _ in range(4):
    purged = bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    purged_total += int(purged or 0)
    if not purged:
        break

bpy.context.view_layer.update()
parts = [o for o in asset.all_objects if o != root]
materials = {
    slot.material for obj in parts for slot in obj.material_slots if slot.material is not None
}
images = {
    node.image
    for material in materials if material.use_nodes and material.node_tree
    for node in material.node_tree.nodes
    if node.type == "TEX_IMAGE" and node.image is not None
}
if len(parts) != 147:
    raise RuntimeError("Expected 147 robot parts after replacing three lower-inset objects with one housing; got " + str(len(parts)))
if len(bpy.data.objects) != 148:
    raise RuntimeError("Unexpected total object count after P05.")
if housing.parent != root or len(root.children) != 147:
    raise RuntimeError("New housing/root hierarchy is invalid.")
if any(name in bpy.data.objects for name in remove_names):
    raise RuntimeError("Photo-mismatched lower inset assembly remains.")
if door.data.materials[0] != service_mat:
    raise RuntimeError("Service door material assignment failed.")
if any(img.packed_file is None for img in images):
    raise RuntimeError("A used image became unpacked.")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT), check_existing=False)

output_hash = sha256_file(OUTPUT)
source_hash_after = sha256_file(SOURCE)
if source_hash_before != source_hash_after:
    raise RuntimeError("P05 unexpectedly modified source r01.")

result = {
    "status": "P05_SAVED_AWAITING_REOPEN_VALIDATION",
    "source": str(SOURCE),
    "source_sha256_before": source_hash_before,
    "source_sha256_after": source_hash_after,
    "source_unchanged": source_hash_before == source_hash_after,
    "output": str(OUTPUT),
    "output_bytes": OUTPUT.stat().st_size,
    "output_sha256": output_hash,
    "removed_objects": remove_names,
    "added_object": housing.name,
    "added_object_dimensions_m": [sx, sy, sz],
    "added_object_center_m": [cx, cy, cz],
    "robot_parts": len(parts),
    "total_objects": len(bpy.data.objects),
    "materials": len(materials),
    "images": len(images),
    "all_used_images_packed": all(img.packed_file is not None for img in images),
    "service_door_material": {
        "name": service_mat.name,
        "base_color": [0.004, 0.006, 0.008, 1.0],
        "metallic": 0.02,
        "roughness": 0.48,
    },
    "marking_panel_material": {
        "name": graphite.name,
        "base_color": [0.045, 0.045, 0.045, 1.0],
        "metallic": 0.08,
        "roughness": 0.45,
    },
    "service_led_emission_strength": led_bsdf.inputs["Emission Strength"].default_value,
    "orphan_ids_purged": purged_total,
    "saved_blend": True,
}
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("P05_RESULT_JSON=" + json.dumps(result, ensure_ascii=False))
print("P05_REPORT=" + str(REPORT))
