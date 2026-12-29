# T41 P03: extract the white self-service toll payment robot as a standalone Blender asset.
# Source R18 is opened read-only and is never saved over.
import bpy
import os
import json
import hashlib
from pathlib import Path
from mathutils import Vector, Matrix

SOURCE = Path("D:/software/blender/projects/models/T41_white_terminal_detail_r18.blend")
OUTPUT = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend")
REPORT = Path("D:/software/blender/projects/reports/T41_P03_robot_only_extract_r01.json")
EXPECTED_SOURCE_SHA256 = "e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d"
SOURCE_COLLECTION = "T41_WHITE_TERMINAL"
ASSET_COLLECTION = "T41_WHITE_TERMINAL_ASSET"
ROOT_NAME = "T41_WHITE_01_ROOT"

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def bounds_for(objects, object_types):
    points = [
        obj.matrix_world @ Vector(corner)
        for obj in objects
        if obj.type in object_types
        for corner in obj.bound_box
    ]
    if not points:
        raise RuntimeError("No geometry found for requested bounds.")
    minimum = [min(p[i] for p in points) for i in range(3)]
    maximum = [max(p[i] for p in points) for i in range(3)]
    return {
        "min": minimum,
        "max": maximum,
        "dimensions": [maximum[i] - minimum[i] for i in range(3)],
        "center": [(minimum[i] + maximum[i]) / 2 for i in range(3)],
    }

if not SOURCE.is_file():
    raise FileNotFoundError(str(SOURCE))
if OUTPUT.exists():
    raise FileExistsError("Refusing to overwrite existing output: " + str(OUTPUT))
if REPORT.exists():
    raise FileExistsError("Refusing to overwrite existing report: " + str(REPORT))

source_hash_before = sha256_file(SOURCE)
if source_hash_before.lower() != EXPECTED_SOURCE_SHA256:
    raise RuntimeError("R18 source SHA-256 mismatch: " + source_hash_before)
if Path(bpy.data.filepath).resolve().as_posix().lower() != SOURCE.resolve().as_posix().lower():
    raise RuntimeError("Blender did not open the expected R18 source file: " + bpy.data.filepath)

source_collection = bpy.data.collections.get(SOURCE_COLLECTION)
if source_collection is None:
    raise RuntimeError("Missing source collection: " + SOURCE_COLLECTION)

robot_objects = list(source_collection.all_objects)
if len(robot_objects) != 149:
    raise RuntimeError("Unexpected robot object count: " + str(len(robot_objects)))

robot_set = set(robot_objects)
source_types = {}
for obj in robot_objects:
    source_types[obj.type] = source_types.get(obj.type, 0) + 1

# Use mesh bounds for the cabinet footprint and bottom. The cable is an attached
# accessory that intentionally extends beyond the cabinet footprint.
body_bounds_before = bounds_for(robot_objects, {"MESH"})
body_center_x = body_bounds_before["center"][0]
body_center_y = body_bounds_before["center"][1]
body_bottom_z = body_bounds_before["min"][2]
normalizer = Matrix.Translation(Vector((-body_center_x, -body_center_y, -body_bottom_z)))

# Preserve every object's world matrix before detaching from the station-wide
# "world" Empty. That Empty has 1,428 unrelated children and must not be copied.
original_world_matrices = {obj.name: obj.matrix_world.copy() for obj in robot_objects}
global_parent = bpy.data.objects.get("world")
global_parent_children = len(global_parent.children) if global_parent else 0
robot_global_parent_children = sum(1 for obj in robot_objects if obj.parent == global_parent)

scene = bpy.context.scene
scene.camera = None

asset_collection = bpy.data.collections.new(ASSET_COLLECTION)
scene.collection.children.link(asset_collection)

root = bpy.data.objects.new(ROOT_NAME, None)
asset_collection.objects.link(root)
root.empty_display_type = "PLAIN_AXES"
root.empty_display_size = 0.18
root.show_in_front = True
root.matrix_world = Matrix.Identity(4)

# Move each of the 149 robot objects into the new collection, detach it from
# the site-wide hierarchy, then apply the same normalization to its world matrix.
for obj in robot_objects:
    for old_collection in list(obj.users_collection):
        old_collection.objects.unlink(obj)
    asset_collection.objects.link(obj)
    obj.parent = None
    obj.matrix_world = original_world_matrices[obj.name]
    obj.parent = root
    obj.matrix_world = normalizer @ original_world_matrices[obj.name]

# Remove every non-robot scene object, including the global Empty and old render rig.
for obj in list(bpy.data.objects):
    if obj not in robot_set and obj != root:
        bpy.data.objects.remove(obj, do_unlink=True)

# Remove all original scene collections; retain only the new asset collection.
for collection in list(bpy.data.collections):
    if collection != asset_collection:
        bpy.data.collections.remove(collection)

# Purge orphaned site geometry/materials/images/fonts. Used dependencies remain.
purged_total = 0
for _ in range(4):
    purged = bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    purged_total += int(purged or 0)
    if not purged:
        break

bpy.context.view_layer.update()

# Recompute asset bounds from original datablock bounds (not evaluated curve bounds).
body_bounds_after = bounds_for(robot_objects, {"MESH"})
full_asset_bounds_after = bounds_for(robot_objects, {"MESH", "CURVE", "FONT"})

used_materials = {
    slot.material
    for obj in robot_objects
    for slot in obj.material_slots
    if slot.material is not None
}
used_images = {
    node.image
    for material in used_materials
    if material.use_nodes and material.node_tree
    for node in material.node_tree.nodes
    if node.type == "TEX_IMAGE" and node.image is not None
}
used_fonts = {
    obj.data.font
    for obj in robot_objects
    if obj.type == "FONT" and obj.data.font is not None
}

object_type_counts = {}
for obj in robot_objects:
    object_type_counts[obj.type] = object_type_counts.get(obj.type, 0) + 1

# Structural assertions: exactly one robot asset, no station objects or rig.
if len(bpy.data.objects) != 150:
    raise RuntimeError("Expected 149 robot parts plus one root; got " + str(len(bpy.data.objects)))
if set(bpy.data.collections) != {asset_collection}:
    raise RuntimeError("Unexpected collections remain in standalone file.")
if len(asset_collection.all_objects) != 150:
    raise RuntimeError("Unexpected object count in asset collection.")
if root.parent is not None or len(root.children) != 149:
    raise RuntimeError("Standalone root hierarchy is invalid.")
if any(obj.parent != root for obj in robot_objects):
    raise RuntimeError("Not all robot parts are parented to the dedicated root.")
if len(used_materials) != 36:
    raise RuntimeError("Material dependency count changed: " + str(len(used_materials)))
if len(used_images) != 14:
    raise RuntimeError("Image dependency count changed: " + str(len(used_images)))
if any(image.packed_file is None for image in used_images):
    raise RuntimeError("At least one used image is not packed.")
if any(font.packed_file is None for font in used_fonts):
    raise RuntimeError("At least one used font is not packed.")
if bpy.data.libraries:
    raise RuntimeError("External linked libraries remain in the standalone file.")
if abs(body_bounds_after["center"][0]) > 1e-4 or abs(body_bounds_after["center"][1]) > 1e-4:
    raise RuntimeError("Body footprint center was not normalized to the origin.")
if abs(body_bounds_after["min"][2]) > 1e-4:
    raise RuntimeError("Body bottom was not normalized to Z=0.")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT), check_existing=False)

source_hash_after = sha256_file(SOURCE)
output_hash = sha256_file(OUTPUT)
if source_hash_after.lower() != EXPECTED_SOURCE_SHA256:
    raise RuntimeError("R18 source file changed unexpectedly.")

result = {
    "status": "P03_EXTRACTED_AWAITING_REOPEN_VALIDATION",
    "source": str(SOURCE),
    "source_sha256_before": source_hash_before,
    "source_sha256_after": source_hash_after,
    "source_unchanged": source_hash_before == source_hash_after,
    "output": str(OUTPUT),
    "output_bytes": OUTPUT.stat().st_size,
    "output_sha256": output_hash,
    "blender_version": bpy.app.version_string,
    "robot_parts": len(robot_objects),
    "root_objects": 1,
    "total_objects": len(bpy.data.objects),
    "object_types": object_type_counts,
    "collections": [collection.name for collection in bpy.data.collections],
    "materials": len(used_materials),
    "images": len(used_images),
    "all_used_images_packed": all(image.packed_file is not None for image in used_images),
    "fonts": [font.name for font in used_fonts],
    "all_used_fonts_packed": all(font.packed_file is not None for font in used_fonts),
    "global_parent_excluded": global_parent is not None,
    "global_parent_total_children_before": global_parent_children,
    "robot_children_of_global_parent_before": robot_global_parent_children,
    "orphan_ids_purged": purged_total,
    "body_bounds_before": body_bounds_before,
    "body_bounds_after": body_bounds_after,
    "full_asset_bounds_after": full_asset_bounds_after,
    "normalization_translation": [-body_center_x, -body_center_y, -body_bottom_z],
    "camera": scene.camera.name if scene.camera else None,
    "external_libraries": len(bpy.data.libraries),
}
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("P03_RESULT_JSON=" + json.dumps(result, ensure_ascii=False))
print("P03_REPORT=" + str(REPORT))
