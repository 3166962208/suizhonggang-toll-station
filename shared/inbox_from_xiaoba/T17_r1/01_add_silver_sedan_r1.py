"""T17 r1: add one detailed silver passenger sedan to the approach lane."""
from pathlib import Path
import bpy, json, math
from mathutils import Vector
SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT / "models", ROOT / "renders", ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)
INPUT = MODELS / "T16_booth_operator_console_visibility_fixed.blend"
OUTPUT = MODELS / "T17_silver_sedan_prototype.blend"
RENDER = RENDERS / "T17_silver_sedan_preview.png"
REPORT = LOGS / "T17_silver_sedan_report.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T16_booth_operator_console_visibility_fixed.blend")
scene = bpy.context.scene
overview_camera = scene.camera
base_count = len(scene.objects)
required = ["T04_Vehicle_Stop_Line", "T05_Lane_Forward_Arrow",
            "Barrier_Arm_White", "T03_Review_Oblique"]
missing = [n for n in required if bpy.data.objects.get(n) is None]
if missing:
    raise RuntimeError("Missing lane foundation objects: " + ", ".join(missing))
if bpy.data.collections.get("30_T17_Vehicle_Prototype"):
    raise RuntimeError("T17 collection already exists; refusing duplicate run")
collection = bpy.data.collections.new("30_T17_Vehicle_Prototype")
scene.collection.children.link(collection)
root = bpy.data.objects.new("T17_Silver_Sedan_Root", None)
collection.objects.link(root)
root.location = (0.0, -13.2, 0.0)
parts = []
def material(name, color, roughness, metallic=0.0, emission=None):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        socket = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        bsdf.inputs[socket].default_value = (*emission, 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 1.4
    return mat
silver = material("T17_Pearl_Silver_Paint", (0.48, 0.53, 0.58), 0.24, 0.72)
dark = material("T17_Gloss_Black_Trim", (0.018, 0.024, 0.031), 0.28, 0.35)
glass = material("T17_Tinted_Glass", (0.035, 0.075, 0.105), 0.16, 0.32)
rubber = material("T17_Tire_Rubber", (0.018, 0.020, 0.022), 0.78, 0.0)
alloy = material("T17_Brushed_Alloy", (0.48, 0.52, 0.56), 0.27, 0.82)
white = material("T17_LED_Headlamp", (0.72, 0.82, 0.92), 0.2, 0.15, (0.72, 0.86, 1.0))
red = material("T17_LED_Tail_Lamp", (0.48, 0.012, 0.018), 0.22, 0.12, (0.8, 0.015, 0.02))
plate = material("T17_License_Plate", (0.78, 0.82, 0.84), 0.5, 0.1)
def mesh_object(name, vertices, faces, mat, bevel=0.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    if bevel:
        mod = obj.modifiers.new("Edge_Radius", "BEVEL")
        mod.width, mod.segments = bevel, 3
        normal = obj.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")
        normal.keep_sharp = True
    parts.append(obj)
    return obj
def box(name, loc, dims, mat, bevel=0.0):
    x, y, z = (v * 0.5 for v in dims)
    verts = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
             (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),
             (1,2,6,5),(2,3,7,6),(3,0,4,7)]
    obj = mesh_object(name, verts, faces, mat, bevel)
    obj.location = loc
    return obj
def quad(name, points, mat):
    return mesh_object(name, points, [(0,1,2,3)], mat)
def cylinder_x(name, loc, radius, depth, mat, sides=32, bevel=0.0):
    x, y, z = loc
    verts = []
    for dx in (-depth * 0.5, depth * 0.5):
        for i in range(sides):
            a = 2 * math.pi * i / sides
            verts.append((x + dx, y + radius * math.cos(a), z + radius * math.sin(a)))
    faces = [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    faces += [tuple(reversed(range(sides))), tuple(range(sides, 2*sides))]
    obj = mesh_object(name, verts, faces, mat, bevel)
    for poly in obj.data.polygons:
        if len(poly.vertices) == 4:
            poly.use_smooth = True
    return obj
def tube(name, start, end, radius, mat, sides=10):
    a, b = Vector(start), Vector(end)
    direction = b - a
    rot = direction.to_track_quat("Z", "Y")
    verts = []
    for base in (a, b):
        for i in range(sides):
            ang = 2 * math.pi * i / sides
            p = base + rot @ Vector((radius * math.cos(ang), radius * math.sin(ang), 0))
            verts.append(tuple(p))
    faces = [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    faces += [tuple(reversed(range(sides))), tuple(range(sides,2*sides))]
    return mesh_object(name, verts, faces, mat)
# Lower body, hood, trunk and cabin shell; vehicle nose faces +Y.
box("T17_Body_Shell", (0,0,0.66), (1.82,4.48,0.62), silver, 0.18)
box("T17_Hood", (0,1.48,0.91), (1.76,1.22,0.18), silver, 0.12)
box("T17_Trunk_Lid", (0,-1.62,0.89), (1.72,0.88,0.17), silver, 0.10)
box("T17_Front_Bumper", (0,2.20,0.43), (1.70,0.14,0.19), dark, 0.055)
box("T17_Rear_Bumper", (0,-2.20,0.43), (1.68,0.14,0.18), dark, 0.05)
for side in (-1,1):
    box("T17_Side_Skirt_%s" % side, (side*0.89,0,0.43), (0.07,2.65,0.18), dark, 0.035)
bottom = [(-0.74,-1.08,0.94),(0.74,-1.08,0.94),(0.74,0.96,0.94),(-0.74,0.96,0.94)]
top = [(-0.61,-0.78,1.49),(0.61,-0.78,1.49),(0.61,0.58,1.49),(-0.61,0.58,1.49)]
cabin_faces = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
mesh_object("T17_Cabin_Shell", bottom + top, cabin_faces, silver, 0.025)
box("T17_Roof", (0,-0.10,1.49), (1.30,1.48,0.10), silver, 0.08)
# Glazing: front/rear windscreens and four side panes.
quad("T17_Front_Windshield", [(-0.62,0.91,1.02),(0.62,0.91,1.02),
    (0.55,0.60,1.44),(-0.55,0.60,1.44)], glass)
quad("T17_Rear_Windshield", [(-0.62,-1.02,1.02),(0.62,-1.02,1.02),
    (0.55,-0.78,1.44),(-0.55,-0.78,1.44)], glass)
for side in (-1,1):
    x = side * 0.746
    quad("T17_Front_Side_Window_%s" % side,
         [(x,0.82,1.04),(x,-0.04,1.04),(side*0.63,-0.04,1.43),(side*0.63,0.56,1.43)], glass)
    quad("T17_Rear_Side_Window_%s" % side,
         [(x,-0.16,1.04),(x,-0.98,1.04),(side*0.63,-0.76,1.43),(side*0.63,-0.16,1.43)], glass)
    tube("T17_A_Pillar_%s" % side, (side*0.75,0.91,1.00), (side*0.62,0.58,1.49), 0.035, silver)
    tube("T17_B_Pillar_%s" % side, (side*0.75,-0.10,1.00), (side*0.62,-0.10,1.49), 0.038, dark)
    tube("T17_C_Pillar_%s" % side, (side*0.75,-1.02,1.00), (side*0.62,-0.78,1.49), 0.035, silver)
    box("T17_Mirror_Housing_%s" % side, (side*0.96,0.63,1.28), (0.20,0.30,0.15), silver, 0.06)
    box("T17_Mirror_Glass_%s" % side, (side*1.065,0.63,1.28), (0.018,0.19,0.085), glass, 0.02)
    for y in (0.18,-0.66):
        box("T17_Door_Handle_%s_%s" % (side,y), (side*0.925,y,0.99), (0.035,0.19,0.045), dark, 0.018)
# Four road wheels with alloy rims and centre hubs.
for side in (-1,1):
    for axle, y in (("Front",1.36),("Rear",-1.36)):
        cylinder_x("T17_%s_Tire_%s" % (axle,side), (side*0.86,y,0.34), 0.32, 0.22, rubber, 40, 0.018)
        cylinder_x("T17_%s_Rim_%s" % (axle,side), (side*0.982,y,0.34), 0.215, 0.028, alloy, 32, 0.008)
        cylinder_x("T17_%s_Hub_%s" % (axle,side), (side*1.002,y,0.34), 0.075, 0.035, dark, 24, 0.006)
# Front grille, LED lamps, rear lamps and registration plates.
box("T17_Front_Grille", (0,2.255,0.72), (0.72,0.035,0.19), dark, 0.035)
for z in (0.67,0.72,0.77):
    box("T17_Grille_Slat_%s" % z, (0,2.279,z), (0.60,0.012,0.012), alloy, 0.004)
for side in (-1,1):
    box("T17_Headlamp_%s" % side, (side*0.59,2.245,0.91), (0.38,0.045,0.14), white, 0.045)
    box("T17_Tail_Lamp_%s" % side, (side*0.59,-2.245,0.91), (0.34,0.045,0.16), red, 0.04)
box("T17_Front_Plate", (0,2.286,0.55), (0.43,0.018,0.105), plate, 0.012)
box("T17_Rear_Plate", (0,-2.286,0.55), (0.43,0.018,0.105), plate, 0.012)
for obj in parts:
    obj.parent = root
    obj["generated_by"] = "T17_r1"
    obj["vehicle_group"] = "silver_passenger_sedan"
# Dedicated three-quarter front review camera and soft vehicle light.
target = Vector((0.0,-13.2,0.88))
cam_data = bpy.data.cameras.new("T17_Vehicle_Review_Data")
cam = bpy.data.objects.new("T17_Vehicle_Review", cam_data)
collection.objects.link(cam)
cam.location = (5.5,-8.8,3.15)
cam.rotation_euler = (target-cam.location).to_track_quat("-Z","Y").to_euler()
cam_data.lens, cam_data.clip_end = 48, 100
light_data = bpy.data.lights.new("T17_Vehicle_Softbox_Data", "AREA")
light_data.energy, light_data.shape, light_data.size = 220, "DISK", 3.2
light = bpy.data.objects.new("T17_Vehicle_Softbox", light_data)
collection.objects.link(light)
light.location = (3.0,-10.2,4.6)
light.rotation_euler = (target-light.location).to_track_quat("-Z","Y").to_euler()
bpy.context.view_layer.update()
world_points = [obj.matrix_world @ Vector(corner) for obj in parts for corner in obj.bound_box]
xmin, xmax = min(p.x for p in world_points), max(p.x for p in world_points)
ymin, ymax = min(p.y for p in world_points), max(p.y for p in world_points)
zmin, zmax = min(p.z for p in world_points), max(p.z for p in world_points)
actual_width, actual_length, actual_height = xmax-xmin, ymax-ymin, zmax-zmin
if actual_width >= 3.5 or actual_length >= 5.0:
    raise RuntimeError("Vehicle exceeds lane envelope: %.3fm x %.3fm" % (actual_width, actual_length))
if len(scene.objects) != base_count + len(parts) + 3:
    raise RuntimeError("Unexpected T17 object count")
scene.render.filepath = str(RENDER)
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x, scene.render.resolution_y = 900, 675
scene.render.resolution_percentage = 100
report = {
    "stage": "T17_r1",
    "input_model": "models/T16_booth_operator_console_visibility_fixed.blend",
    "output_model": "models/T17_silver_sedan_prototype.blend",
    "render": "renders/T17_silver_sedan_preview.png",
    "base_objects": base_count,
    "vehicle_mesh_objects": len(parts),
    "added_objects": len(parts) + 3,
    "total_objects": len(scene.objects),
    "vehicle": "silver passenger sedan, front facing +Y toward toll canopy",
    "vehicle_center_m": [0.0,-13.2,0.0],
    "actual_bounding_dimensions_m": {"length":round(actual_length,3),"width":round(actual_width,3),"height":round(actual_height,3)},
    "lane_width_m": 3.5,
    "side_clearance_m": round((3.5-actual_width)/2,3),
    "arrow_center_y_m": -7.2,
    "front_to_arrow_gap_m": round((-7.2-1.775)-ymax,3),
    "review_camera": cam.name,
    "geometry_validation_passed": True,
    "dimension_status": "provisional photo-based vehicle proportions; not surveyed",
}
REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
scene.camera = overview_camera
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T17 MODEL SAVED",json.dumps(report,ensure_ascii=False),flush=True)
scene.camera = cam
print("T17 VEHICLE RENDER START",flush=True)
bpy.ops.render.render(write_still=True)
scene.camera = overview_camera
print("T17 RENDER SAVED",str(RENDER),flush=True)
print("T17 COMPLETED",flush=True)
