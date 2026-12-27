"""T06 r1: add realistic service-window hardware to the toll booth."""
from pathlib import Path
import bpy
import json
import math
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT / "models", ROOT / "renders", ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)

INPUT = MODELS / "T05_lane_arrow.blend"
OUTPUT = MODELS / "T06_booth_detail.blend"
RENDER = RENDERS / "T06_booth_service_detail_preview.png"
REPORT = LOGS / "T06_booth_detail_report.json"
if not INPUT.is_file():
    raise FileNotFoundError(str(INPUT))
if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Open T05_lane_arrow.blend before running T06")

scene = bpy.context.scene
base_objects = len(scene.objects)
original_camera = scene.camera
required = ("Booth_Service_Glass", "Booth_Service_Counter", "TollBooth_T03_Root")
missing = [name for name in required if bpy.data.objects.get(name) is None]
if missing:
    raise RuntimeError("Required booth objects missing: " + ", ".join(missing))

# Existing booth dimensions from T03: service window faces +X.
BOOTH_X, BOOTH_Y = -2.5, -3.5
FACE_X = -1.93
FRAME_X = -1.885
WINDOW_Z = 1.76
collection = bpy.data.collections.get("15_T06_Booth_Service_Details")
if collection is None:
    collection = bpy.data.collections.new("15_T06_Booth_Service_Details")
    scene.collection.children.link(collection)

def material(name, color, metallic=0.0, roughness=0.45, emission=None):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        raise RuntimeError("Principled BSDF missing for " + name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        for socket in ("Emission Color", "Emission"):
            if socket in bsdf.inputs:
                bsdf.inputs[socket].default_value = (*emission, 1.0)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 1.2
    return mat

ALUMINIUM = material("T06_Anodized_Aluminium", (0.48, 0.53, 0.56), 0.72, 0.32)
DARK = material("T06_Reader_Dark", (0.025, 0.035, 0.043), 0.18, 0.42)
SCREEN = material("T06_Reader_Screen", (0.035, 0.12, 0.17), 0.08, 0.25, (0.04, 0.24, 0.38))
GREEN = material("T06_Status_Green", (0.03, 0.35, 0.08), 0.0, 0.28, (0.08, 0.8, 0.16))
BLACK = material("T06_Speaker_Grille", (0.012, 0.016, 0.019), 0.1, 0.55)

FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
generated = []

def box(name, location, dimensions, mat, rotation=None):
    hx, hy, hz = (v * 0.5 for v in dimensions)
    verts = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
             (-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], FACES)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    if rotation is not None:
        obj.rotation_euler = rotation
    obj["generated_by"] = "T06_r1"
    generated.append(obj)
    return obj

# Aluminium perimeter and mullions sit directly on the existing service glazing.
box("T06_Service_Frame_Left", (FRAME_X, -4.225, WINDOW_Z),
    (0.045, 0.055, 1.05), ALUMINIUM)
box("T06_Service_Frame_Right", (FRAME_X, -2.775, WINDOW_Z),
    (0.045, 0.055, 1.05), ALUMINIUM)
box("T06_Service_Frame_Top", (FRAME_X, BOOTH_Y, 2.285),
    (0.045, 1.50, 0.055), ALUMINIUM)
box("T06_Service_Frame_Bottom", (FRAME_X, BOOTH_Y, 1.235),
    (0.045, 1.50, 0.055), ALUMINIUM)
box("T06_Service_Frame_Vertical_Mullion", (FRAME_X, BOOTH_Y, WINDOW_Z),
    (0.045, 0.035, 0.98), ALUMINIUM)
box("T06_Service_Frame_Horizontal_Mullion", (FRAME_X, BOOTH_Y, WINDOW_Z),
    (0.045, 1.42, 0.025), ALUMINIUM)

# Two angled stainless brackets support the existing transaction shelf.
for index, y in enumerate((-3.98, -3.02)):
    box("T06_Counter_Support_%02d" % index, (-1.78, y, 1.29),
        (0.28, 0.04, 0.04), ALUMINIUM,
        rotation=(0.0, math.radians(-25.0), 0.0))

# Driver-facing card / ticket reader mounted below the transaction shelf.
box("T06_Card_Reader_Housing", (-1.87, BOOTH_Y, 1.045),
    (0.12, 0.28, 0.19), DARK)
box("T06_Card_Reader_Screen", (-1.802, BOOTH_Y, 1.075),
    (0.014, 0.14, 0.075), SCREEN)
box("T06_Card_Reader_Slot", (-1.801, BOOTH_Y, 0.985),
    (0.014, 0.11, 0.018), BLACK)
for index, y in enumerate((-3.56, -3.44)):
    box("T06_Card_Reader_Button_%02d" % index, (-1.801, y, 1.015),
        (0.014, 0.035, 0.025), GREEN)

# Compact intercom and speaker grille beside the upper service window.
box("T06_Intercom_Housing", (-1.88, -4.02, 2.42),
    (0.10, 0.20, 0.14), DARK)
for index, y in enumerate((-4.07, -4.02, -3.97)):
    box("T06_Intercom_Grille_%02d" % index, (-1.823, y, 2.42),
        (0.012, 0.025, 0.012), BLACK)
box("T06_Intercom_Status_Lamp", (-1.821, -3.94, 2.42),
    (0.014, 0.018, 0.022), GREEN)

# Dedicated close-up camera for review; keep the normal overview camera active in the saved model.
camera_data = bpy.data.cameras.new("T06_Booth_Detail_Review_Data")
detail_camera = bpy.data.objects.new("T06_Booth_Detail_Review", camera_data)
collection.objects.link(detail_camera)
detail_camera.location = (0.40, -3.50, 2.30)
target = Vector((-2.18, -3.50, 1.62))
detail_camera.rotation_euler = (target - detail_camera.location).to_track_quat("-Z", "Y").to_euler()
camera_data.lens = 48
camera_data.clip_end = 100
detail_camera["review_only"] = True

scene["stage"] = "T06 r1 booth service-window detail"
scene["T06_dimension_status"] = "provisional, fitted to existing T03 booth geometry"
scene.render.filepath = str(RENDER)
scene.render.resolution_x = 900
scene.render.resolution_y = 600
scene.render.resolution_percentage = 100

report = {
    "stage": "T06_r1",
    "input_model": "models/T05_lane_arrow.blend",
    "output_model": "models/T06_booth_detail.blend",
    "render": "renders/T06_booth_service_detail_preview.png",
    "base_objects": base_objects,
    "added_mesh_objects": len(generated),
    "added_camera_objects": 1,
    "total_objects": len(scene.objects),
    "detail_scope": [
        "aluminium service-window perimeter and mullions",
        "two transaction-shelf support brackets",
        "driver-facing card/ticket reader with screen and slot",
        "intercom housing, speaker grille and status lamp"
    ],
    "dimension_status": "provisional, fitted to existing T03 booth geometry"
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")

# Save with the original overview camera selected; render the detail camera temporarily.
scene.camera = original_camera
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T06 MODEL SAVED", json.dumps(report, ensure_ascii=False), flush=True)
print("T06 DETAIL RENDER START", flush=True)
scene.camera = detail_camera
bpy.ops.render.render(write_still=True)
scene.camera = original_camera
print("T06 DETAIL RENDER SAVED", str(RENDER), flush=True)
print("T06 COMPLETED", flush=True)
