"""T03 r1: toll-lane equipment fitted to the accepted T02 foundation.
All dimensions are provisional photo-based estimates, in metres.
"""
from pathlib import Path
import bpy
import math
import json
from mathutils import Vector

# Resolve repository root whether this script is run from inbox or scripts/.
SCRIPT_PATH = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT_PATH.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Cannot locate repository root containing models/")
MODELS, RENDERS, LOGS = ROOT / "models", ROOT / "renders", ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)

INPUT_MODEL = MODELS / "T02_lane_foundation.blend"
if not INPUT_MODEL.is_file():
    raise FileNotFoundError("Required T02 foundation is missing: " + str(INPUT_MODEL))

scene = bpy.context.scene
BASE_OBJECT_COUNT = len(scene.objects)
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "METERS"

# T02 dimensions: island centres +/-2.5m, island top 0.25m,
# canopy truss underside 5.9m. Existing columns are at y=0;
# island-mounted equipment is deliberately offset from those columns.
P = {
    "island_center_x": 2.5,
    "island_width": 1.5,
    "island_top": 0.25,
    "lane_width": 3.5,
    "truss_bottom": 5.9,
    "booth_y": -3.5,
    "ats_y": -3.5,
    "barrier_y": 3.2,
    "fee_display_y": -6.0,
    "lpr_y": -1.8,
}

def get_collection(name):
    collection = bpy.data.collections.get(name)
    if collection is None:
        collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)
    return collection

COL = {
    "booth": get_collection("09_Toll_Booth"),
    "equipment": get_collection("10_Lane_Equipment"),
    "safety": get_collection("11_Safety_Props"),
    "camera": get_collection("12_T03_Cameras"),
}

def material(name, color, roughness=0.5, metallic=0.0,
             transmission=0.0, emission=None):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1.0)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = mat.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        output = mat.node_tree.nodes.get("Material Output")
        if output is None:
            output = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    for socket_name in ("Transmission Weight", "Transmission"):
        if socket_name in bsdf.inputs:
            bsdf.inputs[socket_name].default_value = transmission
            break
    if emission is not None:
        for socket_name in ("Emission Color", "Emission"):
            if socket_name in bsdf.inputs:
                bsdf.inputs[socket_name].default_value = (*emission, 1.0)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 2.0
    return mat

M = {
    "white": material("T03_Enamel_White", (0.83, 0.85, 0.84), 0.38, 0.12),
    "blue": material("T03_Booth_Blue", (0.055, 0.16, 0.48), 0.38, 0.12),
    "roof": material("T03_Booth_Roof", (0.68, 0.71, 0.72), 0.42, 0.25),
    "glass": material("T03_Booth_Glass", (0.68, 0.82, 0.90), 0.12, 0.0, 0.72),
    "steel": material("T03_Galvanized_Steel", (0.48, 0.51, 0.53), 0.36, 0.65),
    "dark": material("T03_Equipment_Dark", (0.045, 0.052, 0.06), 0.52, 0.18),
    "orange": material("T03_Safety_Orange", (0.92, 0.31, 0.035), 0.48, 0.0),
    "red": material("T03_Barrier_Red", (0.78, 0.035, 0.025), 0.5, 0.0),
    "green": material("T03_Display_Green", (0.035, 0.24, 0.07), 0.24, 0.0, 0.0, (0.08, 0.95, 0.18)),
    "screen": material("T03_Display_Blue", (0.018, 0.055, 0.10), 0.22, 0.0, 0.0, (0.08, 0.35, 0.95)),
    "black": material("T03_Hazard_Black", (0.025, 0.028, 0.03), 0.65, 0.0),
}

BOX_FACES = [
    (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
    (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
]

def mesh_object(name, vertices, faces, mat, collection):
    data = bpy.data.meshes.new(name + "_Mesh")
    data.from_pydata(vertices, [], faces)
    data.materials.append(mat)
    data.update()
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj["generated_by"] = "T03_r1"
    return obj

def box(name, location, dimensions, mat, collection, bevel=0.0, rotation=None):
    hx, hy, hz = (v * 0.5 for v in dimensions)
    vertices = [
        (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
        (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
    ]
    obj = mesh_object(name, vertices, BOX_FACES, mat, collection)
    obj.location = location
    if rotation is not None:
        obj.rotation_euler = rotation
    if bevel > 0:
        mod = obj.modifiers.new("Edge_Radius", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        normal = obj.modifiers.new("Weighted_Corner_Normals", "WEIGHTED_NORMAL")
        normal.keep_sharp = True
    return obj

def tube(name, start, end, radius, mat, collection, sides=12):
    a, b = Vector(start), Vector(end)
    direction = b - a
    if direction.length < 1e-7:
        raise ValueError("Zero-length tube: " + name)
    rotation = direction.to_track_quat("Z", "Y")
    vertices = []
    for base in (a, b):
        for i in range(sides):
            angle = 2.0 * math.pi * i / sides
            point = base + rotation @ Vector((
                radius * math.cos(angle), radius * math.sin(angle), 0.0
            ))
            vertices.append(tuple(point))
    faces = [
        (i, (i + 1) % sides, (i + 1) % sides + sides, i + sides)
        for i in range(sides)
    ]
    faces.extend([tuple(reversed(range(sides))), tuple(range(sides, 2 * sides))])
    obj = mesh_object(name, vertices, faces, mat, collection)
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return obj

def cylinder(name, location, radius, depth, mat, collection, sides=16):
    x, y, z = location
    return tube(
        name, (x, y, z - depth * 0.5), (x, y, z + depth * 0.5),
        radius, mat, collection, sides
    )

def add_empty(name, collection):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj["generated_by"] = "T03_r1"
    return obj

def parent_parts(parent, parts):
    for obj in parts:
        obj.parent = parent

# 1. Toll booth on the left island. Driver-facing service window points +X.
booth_x, booth_y = -2.5, P["booth_y"]
booth_root = add_empty("TollBooth_T03_Root", COL["booth"])
booth_parts = []
booth_parts.append(box("Booth_Blue_Plinth", (booth_x, booth_y, 0.42),
    (1.32, 1.92, 0.34), M["blue"], COL["booth"], 0.025))
booth_parts.append(box("Booth_Floor", (booth_x, booth_y, 0.63),
    (1.12, 1.72, 0.08), M["dark"], COL["booth"], 0.008))

wall_bottom, wall_top = 0.67, 2.78
wall_center = (wall_bottom + wall_top) * 0.5
wall_height = wall_top - wall_bottom
booth_parts.append(box("Booth_Rear_Wall", (booth_x, booth_y + 0.83, wall_center),
    (1.12, 0.07, wall_height), M["white"], COL["booth"], 0.008))
booth_parts.append(box("Booth_Left_Wall", (booth_x - 0.535, booth_y, wall_center),
    (0.07, 1.72, wall_height), M["white"], COL["booth"], 0.008))
booth_parts.append(box("Booth_Front_Lower", (booth_x, booth_y - 0.83, 0.98),
    (1.12, 0.07, 0.62), M["white"], COL["booth"], 0.006))
booth_parts.append(box("Booth_Front_Upper", (booth_x, booth_y - 0.83, 2.53),
    (1.12, 0.07, 0.50), M["white"], COL["booth"], 0.006))
for side in (-1, 1):
    booth_parts.append(box("Booth_Front_Jamb_" + str(side),
        (booth_x + side * 0.43, booth_y - 0.83, 1.77),
        (0.26, 0.07, 0.96), M["white"], COL["booth"], 0.004))
booth_parts.append(box("Booth_Front_Glass", (booth_x, booth_y - 0.872, 1.77),
    (0.60, 0.018, 0.88), M["glass"], COL["booth"]))
booth_parts.append(box("Booth_Service_Lower", (booth_x + 0.535, booth_y, 0.96),
    (0.07, 1.72, 0.58), M["white"], COL["booth"], 0.006))
booth_parts.append(box("Booth_Service_Upper", (booth_x + 0.535, booth_y, 2.54),
    (0.07, 1.72, 0.48), M["white"], COL["booth"], 0.006))
for side in (-1, 1):
    booth_parts.append(box("Booth_Service_Jamb_" + str(side),
        (booth_x + 0.535, booth_y + side * 0.79, 1.76),
        (0.07, 0.14, 1.10), M["white"], COL["booth"], 0.004))
booth_parts.append(box("Booth_Service_Glass", (booth_x + 0.577, booth_y, 1.76),
    (0.018, 1.42, 0.98), M["glass"], COL["booth"]))
booth_parts.append(box("Booth_Service_Counter", (booth_x + 0.73, booth_y, 1.36),
    (0.36, 1.48, 0.075), M["steel"], COL["booth"], 0.008))
booth_parts.append(box("Booth_Roof_Cap", (booth_x, booth_y, 2.91),
    (1.40, 1.98, 0.20), M["roof"], COL["booth"], 0.018))
booth_parts.append(box("Booth_Roof_Top", (booth_x, booth_y, 3.025),
    (1.30, 1.88, 0.055), M["dark"], COL["booth"], 0.006))
booth_parts.append(box("Booth_Red_Fascia", (booth_x, booth_y - 1.005, 2.91),
    (1.38, 0.025, 0.055), M["red"], COL["booth"]))
booth_parts.append(box("Booth_Interior_Desk", (booth_x - 0.05, booth_y + 0.10, 1.05),
    (0.66, 0.52, 0.72), M["steel"], COL["booth"], 0.012))
booth_parts.append(box("Booth_Interior_Monitor", (booth_x + 0.18, booth_y - 0.12, 1.58),
    (0.06, 0.28, 0.22), M["screen"], COL["booth"], 0.004))

# Crash frame remains inside the 1.5m-wide island.
frame_x = (booth_x - 0.69, booth_x + 0.69)
frame_y = (booth_y - 0.98, booth_y + 0.98)
for ix, x in enumerate(frame_x):
    for iy, y in enumerate(frame_y):
        booth_parts.append(cylinder("Booth_Crash_Post_%d_%d" % (ix, iy),
            (x, y, 1.88), 0.055, 3.26, M["black"], COL["booth"], 16))
        booth_parts.append(cylinder("Booth_Crash_Orange_Band_%d_%d" % (ix, iy),
            (x, y, 0.58), 0.061, 0.12, M["orange"], COL["booth"], 16))
        booth_parts.append(cylinder("Booth_Crash_Orange_Band_Top_%d_%d" % (ix, iy),
            (x, y, 3.22), 0.061, 0.12, M["orange"], COL["booth"], 16))
for x in frame_x:
    booth_parts.append(tube("Booth_Crash_Rail_Y_" + str(x),
        (x, frame_y[0], 3.51), (x, frame_y[1], 3.51),
        0.045, M["steel"], COL["booth"], 12))
for y in frame_y:
    booth_parts.append(tube("Booth_Crash_Rail_X_" + str(y),
        (frame_x[0], y, 3.51), (frame_x[1], y, 3.51),
        0.045, M["steel"], COL["booth"], 12))
parent_parts(booth_root, booth_parts)

# 2. ATS/self-service terminal on the opposite island.
ats_x, ats_y = 2.5, P["ats_y"]
ats_root = add_empty("ATS_T03_Root", COL["equipment"])
ats_parts = []
ats_parts.append(box("ATS_Main_Cabinet", (ats_x, ats_y, 1.06),
    (0.56, 0.72, 1.62), M["white"], COL["equipment"], 0.025))
ats_parts.append(box("ATS_Black_Base", (ats_x, ats_y, 0.36),
    (0.58, 0.74, 0.20), M["dark"], COL["equipment"], 0.012))
ats_parts.append(box("ATS_Top_Cap", (ats_x, ats_y, 1.90),
    (0.62, 0.78, 0.12), M["dark"], COL["equipment"], 0.012))
ats_parts.append(box("ATS_Orange_Fascia", (ats_x - 0.293, ats_y, 1.08),
    (0.018, 0.50, 1.10), M["orange"], COL["equipment"], 0.003))
ats_parts.append(box("ATS_Touch_Screen", (ats_x - 0.307, ats_y - 0.015, 1.40),
    (0.018, 0.27, 0.28), M["screen"], COL["equipment"], 0.003))
ats_parts.append(box("ATS_Card_Slot", (ats_x - 0.309, ats_y - 0.015, 1.10),
    (0.02, 0.16, 0.055), M["dark"], COL["equipment"]))
ats_parts.append(box("ATS_Receipt_Slot", (ats_x - 0.309, ats_y - 0.015, 0.88),
    (0.02, 0.18, 0.045), M["steel"], COL["equipment"]))
ats_parts.append(cylinder("ATS_Status_Beacon", (ats_x, ats_y, 2.02),
    0.055, 0.10, M["green"], COL["equipment"], 16))
parent_parts(ats_root, ats_parts)

# 3. Barrier gate, shown lowered across the lane, on the left island.
barrier_x, barrier_y = -2.5, P["barrier_y"]
barrier_root = add_empty("Barrier_T03_Root", COL["equipment"])
barrier_parts = []
barrier_parts.append(box("Barrier_Motor_Pedestal", (barrier_x, barrier_y, 0.84),
    (0.58, 0.72, 1.18), M["orange"], COL["equipment"], 0.018))
barrier_parts.append(box("Barrier_Motor_Cap", (barrier_x, barrier_y, 1.45),
    (0.62, 0.76, 0.08), M["dark"], COL["equipment"], 0.008))
pivot_x = barrier_x + 0.34
barrier_parts.append(cylinder("Barrier_Hinge", (pivot_x, barrier_y, 1.12),
    0.095, 0.22, M["steel"], COL["equipment"], 20))
arm_end_x = 1.75
arm_length = arm_end_x - pivot_x
arm_center_x = (pivot_x + arm_end_x) * 0.5
barrier_parts.append(box("Barrier_Arm_White", (arm_center_x, barrier_y, 1.12),
    (arm_length, 0.105, 0.075), M["white"], COL["equipment"], 0.012))
stripe_count = 10
stripe_width = arm_length / stripe_count
for i in range(stripe_count):
    if i % 2 == 0:
        x = pivot_x + (i + 0.5) * stripe_width
        barrier_parts.append(box("Barrier_Arm_Red_Stripe_%02d" % i,
            (x, barrier_y, 1.12), (stripe_width * 0.72, 0.112, 0.079),
            M["red"], COL["equipment"], 0.003))
barrier_parts.append(box("Barrier_Arm_End_Cap", (arm_end_x - 0.035, barrier_y, 1.12),
    (0.07, 0.12, 0.09), M["orange"], COL["equipment"], 0.004))
parent_parts(barrier_root, barrier_parts)

# 4. Fee display on the approach side of the right island.
fee_x, fee_y = 2.5, P["fee_display_y"]
fee_root = add_empty("FeeDisplay_T03_Root", COL["equipment"])
fee_parts = []
fee_parts.append(cylinder("Fee_Display_Post", (fee_x, fee_y, 1.16),
    0.055, 1.82, M["steel"], COL["equipment"], 16))
fee_parts.append(box("Fee_Display_Housing", (fee_x, fee_y, 2.12),
    (0.92, 0.18, 0.56), M["dark"], COL["equipment"], 0.012))
fee_parts.append(box("Fee_Display_Screen", (fee_x, fee_y - 0.096, 2.12),
    (0.72, 0.018, 0.36), M["green"], COL["equipment"], 0.003))
fee_parts.append(box("Fee_Display_Upper_Visor", (fee_x, fee_y - 0.12, 2.43),
    (0.88, 0.08, 0.055), M["orange"], COL["equipment"], 0.004))
parent_parts(fee_root, fee_parts)

# 5. LPR camera pole on the outer edge of the right island.
lpr_x, lpr_y = 3.0, P["lpr_y"]
lpr_root = add_empty("LPRCamera_T03_Root", COL["equipment"])
lpr_parts = []
lpr_parts.append(cylinder("LPR_Pole", (lpr_x, lpr_y, 2.55),
    0.052, 4.60, M["steel"], COL["equipment"], 16))
lpr_parts.append(tube("LPR_Camera_Bracket", (lpr_x, lpr_y, 4.62),
    (2.72, lpr_y, 4.62), 0.035, M["steel"], COL["equipment"], 12))
lpr_parts.append(box("LPR_Camera_Housing", (2.61, lpr_y, 4.62),
    (0.34, 0.24, 0.19), M["dark"], COL["equipment"], 0.012))
lpr_parts.append(tube("LPR_Camera_Lens", (2.43, lpr_y, 4.62),
    (2.48, lpr_y, 4.62), 0.055, M["screen"], COL["equipment"], 16))
lpr_parts.append(box("LPR_Flash_Housing", (2.70, lpr_y - 0.17, 4.60),
    (0.16, 0.10, 0.13), M["white"], COL["equipment"], 0.006))
parent_parts(lpr_root, lpr_parts)

# 6. ETC readers and lane indicator suspended below the canopy truss.
etc_root = add_empty("ETC_Overhead_T03_Root", COL["equipment"])
etc_parts = []
for side, x in (("L", -0.95), ("R", 0.95)):
    etc_parts.append(tube("ETC_Hanger_" + side, (x, -2.3, 5.95),
        (x, -2.3, 5.54), 0.025, M["steel"], COL["equipment"], 10))
    etc_parts.append(box("ETC_Reader_" + side, (x, -2.3, 5.43),
        (0.48, 0.38, 0.18), M["white"], COL["equipment"], 0.012))
    etc_parts.append(box("ETC_Reader_Face_" + side, (x, -2.50, 5.43),
        (0.30, 0.018, 0.09), M["screen"], COL["equipment"], 0.003))
for side, x in (("L", -0.48), ("R", 0.48)):
    etc_parts.append(tube("Lane_Indicator_Hanger_" + side, (x, -4.25, 5.95),
        (x, -4.25, 5.57), 0.022, M["steel"], COL["equipment"], 10))
etc_parts.append(box("Lane_Indicator_Housing", (0.0, -4.25, 5.42),
    (1.28, 0.16, 0.42), M["dark"], COL["equipment"], 0.012))
etc_parts.append(box("Lane_Indicator_Green", (0.32, -4.34, 5.42),
    (0.34, 0.018, 0.22), M["green"], COL["equipment"], 0.003))
etc_parts.append(box("Lane_Indicator_Red", (-0.32, -4.34, 5.42),
    (0.34, 0.018, 0.22), M["red"], COL["equipment"], 0.003))
parent_parts(etc_root, etc_parts)

# 7. Reflective delineator posts near both island edges.
safety_root = add_empty("LaneSafety_T03_Root", COL["safety"])
safety_parts = []
for side, x in (("L", -1.69), ("R", 1.69)):
    for index, y in enumerate((-9.0, -7.0, 7.0, 9.0)):
        safety_parts.append(cylinder("Delineator_%s_%02d" % (side, index),
            (x, y, 0.66), 0.042, 0.82, M["white"], COL["safety"], 14))
        safety_parts.append(cylinder("Delineator_Red_Band_%s_%02d" % (side, index),
            (x, y, 0.78), 0.045, 0.12, M["red"], COL["safety"], 14))
        safety_parts.append(cylinder("Delineator_Base_%s_%02d" % (side, index),
            (x, y, 0.30), 0.075, 0.10, M["dark"], COL["safety"], 16))
parent_parts(safety_root, safety_parts)

# 8. Dedicated review camera; preserve T02 cameras for comparison.
def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

camera_data = bpy.data.cameras.new("T03_Review_Oblique_Data")
camera = bpy.data.objects.new("T03_Review_Oblique", camera_data)
COL["camera"].objects.link(camera)
camera.location = (9.0, -19.5, 6.4)
camera_data.lens = 37
camera_data.clip_end = 150
aim(camera, (0.0, -0.2, 3.0))
scene.camera = camera

driver_data = bpy.data.cameras.new("T03_Driver_Review_Data")
driver_camera = bpy.data.objects.new("T03_Driver_Review", driver_data)
COL["camera"].objects.link(driver_camera)
driver_camera.location = (0.0, -18.5, 2.0)
driver_data.lens = 32
driver_data.clip_end = 100
aim(driver_camera, (0.0, 2.0, 2.0))

# Render settings remain compatible with the T02 CPU-only environment.
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.render.threads_mode = "FIXED"
scene.render.threads = 2
scene.render.resolution_x = 900
scene.render.resolution_y = 600
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(RENDERS / "T03_lane_equipment_preview.png")
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"

scene["project"] = "Suizhonggang Toll Station"
scene["stage"] = "T03 r1 lane equipment"
scene["dimension_status"] = "Provisional photo-based estimates; NOT construction drawings"
scene["T03_parameters_m"] = json.dumps(P, ensure_ascii=False)

generated = [obj for obj in scene.objects if obj.get("generated_by") == "T03_r1"]
generated_meshes = [obj for obj in generated if obj.type == "MESH"]
required_objects = [
    "Booth_Service_Glass", "ATS_Main_Cabinet", "Barrier_Arm_White",
    "Fee_Display_Screen", "LPR_Camera_Housing", "ETC_Reader_L",
    "Lane_Indicator_Housing", "Delineator_L_00",
]
missing = [name for name in required_objects if bpy.data.objects.get(name) is None]
if missing:
    raise RuntimeError("T03 geometry validation failed; missing: " + ", ".join(missing))

report = {
    "stage": "T03_r1",
    "input_model": "models/T02_lane_foundation.blend",
    "output_model": "models/T03_lane_equipment.blend",
    "render": "renders/T03_lane_equipment_preview.png",
    "base_objects": BASE_OBJECT_COUNT,
    "added_objects": len(generated),
    "added_mesh_objects": len(generated_meshes),
    "total_objects": len(scene.objects),
    "total_mesh_objects": sum(obj.type == "MESH" for obj in scene.objects),
    "added_vertices": sum(len(obj.data.vertices) for obj in generated_meshes),
    "required_object_check": "passed",
    "missing_required_objects": missing,
    "equipment": [
        "toll booth with driver-facing window and crash frame",
        "ATS/self-service terminal",
        "lowered barrier gate with red-white stripes",
        "fee display",
        "LPR camera pole",
        "suspended ETC readers and lane indicator",
        "reflective delineator posts",
    ],
    "parameters_m": P,
    "dimension_status": "provisional, no surveyed dimensions",
}
(LOGS / "T03_equipment_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)

# Save native model before rendering, so a render failure does not lose geometry.
output_model = MODELS / "T03_lane_equipment.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(output_model))
print("T03 MODEL SAVED", json.dumps(report, ensure_ascii=False), flush=True)
print("T03 RENDER START", flush=True)
bpy.ops.render.render(write_still=True)
print("T03 RENDER SAVED", str(RENDERS / "T03_lane_equipment_preview.png"), flush=True)
print("T03 COMPLETED", flush=True)
