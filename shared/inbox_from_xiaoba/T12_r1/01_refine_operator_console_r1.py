"""T12 r1: correct operator-console framing and keyboard key geometry."""
from pathlib import Path
import bpy
import json
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT / "models", ROOT / "renders", ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)

INPUT = MODELS / "T11_booth_operator_console.blend"
OUTPUT = MODELS / "T12_booth_operator_console_refined.blend"
RENDER = RENDERS / "T12_booth_operator_console_preview.png"
REPORT = LOGS / "T12_booth_operator_console_report.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T11_booth_operator_console.blend")

scene = bpy.context.scene
overview_camera = scene.camera
base_count = len(scene.objects)
remove_names = [
    "T11_Keyboard_Key_Row_01",
    "T11_Keyboard_Key_Row_02",
    "T11_Keyboard_Key_Row_03",
]
required = [
    "T11_Keyboard_Base", "T11_Interior_Review",
    "T11_Monitor_Bezel", "T11_Monitor_Display", "T11_Mouse_Body",
]
missing = [n for n in required if bpy.data.objects.get(n) is None]
missing += [n for n in remove_names if bpy.data.objects.get(n) is None]
if missing:
    raise RuntimeError("Required T11 objects missing: " + ", ".join(missing))
if bpy.data.collections.get("19_T12_Keyboard_Refinement"):
    raise RuntimeError("T12 collection already exists; refusing duplicate run")

keyboard = bpy.data.objects["T11_Keyboard_Base"]
camera = bpy.data.objects["T11_Interior_Review"]
if keyboard.type != "MESH" or camera.type != "CAMERA":
    raise RuntimeError("Keyboard base or review camera has an unexpected type")
bpy.context.view_layer.update()
kx, ky = keyboard.location.x, keyboard.location.y
base_top = keyboard.location.z + keyboard.dimensions.z * 0.5
if keyboard.dimensions.x < 0.18 or keyboard.dimensions.y < 0.28:
    raise RuntimeError("Unexpected keyboard base dimensions")

collection = bpy.data.collections.new("19_T12_Keyboard_Refinement")
scene.collection.children.link(collection)

key_mat = bpy.data.materials.get("T12_Keyboard_Keycap_Mat")
if key_mat is None:
    key_mat = bpy.data.materials.new("T12_Keyboard_Keycap_Mat")
key_mat.diffuse_color = (0.16, 0.18, 0.19, 1.0)
key_mat.use_nodes = True
key_bsdf = key_mat.node_tree.nodes.get("Principled BSDF")
if key_bsdf is None:
    raise RuntimeError("Keyboard keycap Principled BSDF missing")
key_bsdf.inputs["Base Color"].default_value = (0.16, 0.18, 0.19, 1.0)
key_bsdf.inputs["Roughness"].default_value = 0.42

space_mat = bpy.data.materials.get("T12_Keyboard_Spacebar_Mat")
if space_mat is None:
    space_mat = bpy.data.materials.new("T12_Keyboard_Spacebar_Mat")
space_mat.diffuse_color = (0.22, 0.24, 0.25, 1.0)
space_mat.use_nodes = True
space_bsdf = space_mat.node_tree.nodes.get("Principled BSDF")
if space_bsdf is None:
    raise RuntimeError("Spacebar Principled BSDF missing")
space_bsdf.inputs["Base Color"].default_value = (0.22, 0.24, 0.25, 1.0)
space_bsdf.inputs["Roughness"].default_value = 0.4

FACES = [
    (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
    (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
]
def append_box(vertices, faces, center, size):
    x, y, z = center
    hx, hy, hz = (v * 0.5 for v in size)
    points = [
        (x-hx,y-hy,z-hz),(x+hx,y-hy,z-hz),
        (x+hx,y+hy,z-hz),(x-hx,y+hy,z-hz),
        (x-hx,y-hy,z+hz),(x+hx,y-hy,z+hz),
        (x+hx,y+hy,z+hz),(x-hx,y+hy,z+hz),
    ]
    start = len(vertices)
    vertices.extend(points)
    faces.extend([tuple(start + i for i in face) for face in FACES])

# Five rows across keyboard depth and seven columns across its width.
row_offsets = (-0.072, -0.036, 0.0, 0.036, 0.072)
column_offsets = (-0.126, -0.084, -0.042, 0.0, 0.042, 0.084, 0.126)
key_z = base_top + 0.003
key_size = (0.027, 0.032, 0.008)
vertices, faces = [], []
key_count = 0
for row, dx in enumerate(row_offsets):
    for column, dy in enumerate(column_offsets):
        if row == 4 and column in (2, 3, 4):
            continue
        append_box(vertices, faces, (kx + dx, ky + dy, key_z), key_size)
        key_count += 1
if key_count != 32:
    raise RuntimeError("Unexpected keyboard key count: %d" % key_count)

key_mesh = bpy.data.meshes.new("T12_Keyboard_Keycaps_Mesh")
key_mesh.from_pydata(vertices, [], faces)
key_mesh.materials.append(key_mat)
key_mesh.update()
key_obj = bpy.data.objects.new("T12_Keyboard_Keycaps", key_mesh)
collection.objects.link(key_obj)
key_obj["generated_by"] = "T12_r1"
key_obj["key_count"] = key_count
bevel = key_obj.modifiers.new("Keycap_Edge_Radius", "BEVEL")
bevel.width, bevel.segments = 0.002, 2
key_obj.modifiers.new("Keycap_Weighted_Normals", "WEIGHTED_NORMAL")

space_vertices, space_faces = [], []
append_box(space_vertices, space_faces, (kx + row_offsets[4], ky, key_z),
           (0.027, 0.124, 0.008))
space_mesh = bpy.data.meshes.new("T12_Keyboard_Spacebar_Mesh")
space_mesh.from_pydata(space_vertices, [], space_faces)
space_mesh.materials.append(space_mat)
space_mesh.update()
space_obj = bpy.data.objects.new("T12_Keyboard_Spacebar", space_mesh)
collection.objects.link(space_obj)
space_obj["generated_by"] = "T12_r1"
space_bevel = space_obj.modifiers.new("Spacebar_Edge_Radius", "BEVEL")
space_bevel.width, space_bevel.segments = 0.002, 2
space_obj.modifiers.new("Spacebar_Weighted_Normals", "WEIGHTED_NORMAL")

# Remove only the three obsolete long strips from T11.
for name in remove_names:
    bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)

# Aim at the actual display centre; the old target was offset by about 0.19m in Y.
target = Vector((-2.32, -3.62, 1.57))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 24
camera.data.clip_start = 0.02
camera.data.clip_end = 10
camera["T12_review_target"] = list(target)

scene.render.filepath = str(RENDER)
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x, scene.render.resolution_y = 900, 675
scene.render.resolution_percentage = 100

bpy.context.view_layer.update()
if len(scene.objects) != base_count - 1:
    raise RuntimeError("Unexpected final object count: %d" % len(scene.objects))
report = {
    "stage": "T12_r1",
    "input_model": "models/T11_booth_operator_console.blend",
    "output_model": "models/T12_booth_operator_console_refined.blend",
    "render": "renders/T12_booth_operator_console_preview.png",
    "base_objects": base_count,
    "removed_objects": remove_names,
    "added_objects": [key_obj.name, space_obj.name],
    "keyboard_key_count": key_count,
    "camera": camera.name,
    "camera_location": list(camera.location),
    "camera_target": list(target),
    "camera_lens_mm": camera.data.lens,
    "total_objects": len(scene.objects),
    "geometry_validation_passed": True,
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Keep the original overview camera active in the saved native model.
scene.camera = overview_camera
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T12 MODEL SAVED", json.dumps(report, ensure_ascii=False), flush=True)
scene.camera = camera
print("T12 INTERIOR RENDER START", flush=True)
bpy.ops.render.render(write_still=True)
scene.camera = overview_camera
print("T12 RENDER SAVED", str(RENDER), flush=True)
print("T12 COMPLETED", flush=True)
