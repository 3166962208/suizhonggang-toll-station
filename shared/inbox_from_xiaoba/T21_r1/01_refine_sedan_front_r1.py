"""T21 r1: refine the sedan front grille and headlamp assemblies."""
from pathlib import Path
import bpy, bmesh, json, math
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None: raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT/"models", ROOT/"renders", ROOT/"logs"
for folder in (MODELS, RENDERS, LOGS): folder.mkdir(parents=True, exist_ok=True)

INPUT = MODELS/"T20_silver_sedan_wheels_rebuilt.blend"
OUTPUT = MODELS/"T21_silver_sedan_front_refined.blend"
RENDER = RENDERS/"T21_silver_sedan_front_preview.png"
REPORT = LOGS/"T21_silver_sedan_front_report.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T20_silver_sedan_wheels_rebuilt.blend")

scene = bpy.context.scene
overview_camera = scene.camera
root = bpy.data.objects.get("T17_Silver_Sedan_Root")
if root is None or overview_camera is None: raise RuntimeError("Vehicle root or overview camera missing")
required = ["T17_Front_Bumper","T17_Front_Plate","T17_Hood","T17_Front_Grille",
            "T17_Grille_Slat_0.67","T17_Grille_Slat_0.72","T17_Grille_Slat_0.77",
            "T17_Headlamp_-1","T17_Headlamp_1","T17_Vehicle_Review"]
missing = [n for n in required if bpy.data.objects.get(n) is None]
if missing: raise RuntimeError("T20 actual-name validation failed: "+", ".join(missing))
if bpy.data.collections.get("34_T21_Front_Fascia"): raise RuntimeError("T21 collection already exists")
base_count = len(scene.objects)
collection = bpy.data.collections.new("34_T21_Front_Fascia")
scene.collection.children.link(collection)
created, removed = [], []

def material(name, color, roughness, metallic=0.0, emission=None):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color,1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color,1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if socket: socket.default_value = (*emission,1.0)
        strength = bsdf.inputs.get("Emission Strength")
        if strength: strength.default_value = 0.45
    return mat

black = material("T21_Grille_Recess", (0.012,0.017,0.022), 0.34, 0.18)
chrome = material("T21_Satin_Chrome", (0.58,0.64,0.69), 0.24, 0.88)
lens = material("T21_Headlamp_Lens", (0.56,0.70,0.82), 0.16, 0.28, (0.28,0.48,0.68))
projector = material("T21_Projector_Reflector", (0.82,0.86,0.90), 0.18, 0.82, (0.35,0.48,0.62))
amber = material("T21_Indicator_Amber", (0.95,0.28,0.035), 0.22, 0.12, (0.8,0.12,0.01))
badge_mat = material("T21_Generic_Badge", (0.28,0.34,0.39), 0.2, 0.9)

def add_mesh(name, verts, faces, mat, loc, bevel=0.0):
    mesh = bpy.data.meshes.new(name+"_Mesh")
    mesh.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.parent = root
    obj.location = loc
    if bevel:
        mod = obj.modifiers.new("Soft_Edge_Radius","BEVEL")
        mod.width, mod.segments = bevel, 3
        obj.modifiers.new("Weighted_Normals","WEIGHTED_NORMAL")
    obj["generated_by"] = "T21_r1"
    created.append(obj.name)
    return obj

def box(name, loc, dims, mat, bevel=0.0):
    x,y,z = (v*0.5 for v in dims)
    verts = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
             (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
             (2,3,7,6),(3,0,4,7)]
    return add_mesh(name,verts,faces,mat,loc,bevel)

def cylinder_y(name, loc, radius, depth, mat, sides=32):
    verts = []
    for y in (-depth/2,depth/2):
        for i in range(sides):
            a = 2*math.pi*i/sides
            verts.append((radius*math.cos(a),y,radius*math.sin(a)))
    faces = [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    faces += [tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
    return add_mesh(name,verts,faces,mat,loc,0.002)

# Remove only the six flat original grille/headlamp objects; preserve bumper, plate and hood.
old_fascia = ["T17_Front_Grille","T17_Grille_Slat_0.67","T17_Grille_Slat_0.72",
              "T17_Grille_Slat_0.77","T17_Headlamp_-1","T17_Headlamp_1"]
for name in old_fascia:
    obj = bpy.data.objects.get(name)
    if obj:
        bpy.data.objects.remove(obj,do_unlink=True)
        removed.append(name)
if len(removed) != 6: raise RuntimeError(f"Expected 6 old fascia objects, removed {len(removed)}")

# Recessed grille, four-piece satin frame, five horizontal slats and a generic badge.
box("T21_Grille_Backplate",(0,2.268,0.72),(0.78,0.026,0.19),black,0.012)
box("T21_Grille_Frame_Top",(0,2.292,0.824),(0.84,0.035,0.018),chrome,0.006)
box("T21_Grille_Frame_Bottom",(0,2.292,0.616),(0.84,0.035,0.018),chrome,0.006)
for side in (-1,1):
    box(f"T21_Grille_Frame_Side_{side}",(side*0.411,2.292,0.72),(0.018,0.035,0.22),chrome,0.006)
for i,z in enumerate((0.65,0.685,0.72,0.755,0.79)):
    box(f"T21_Grille_Slat_{i}",(0,2.301,z),(0.755,0.014,0.009),chrome,0.003)
cylinder_y("T21_Grille_Badge_Base",(0,2.311,0.72),0.043,0.014,black,40)
cylinder_y("T21_Grille_Badge_Chrome",(0,2.321,0.72),0.031,0.012,badge_mat,40)

# Layered headlamp housings with projector optics, DRL and amber side markers.
for side in (-1,1):
    x = side*0.59
    box(f"T21_Headlamp_Housing_{side}",(x,2.266,0.91),(0.425,0.052,0.17),black,0.035)
    box(f"T21_Headlamp_Clear_Lens_{side}",(x,2.298,0.91),(0.386,0.018,0.132),lens,0.027)
    for j,offset in enumerate((-0.085,0.085)):
        px = x+offset
        cylinder_y(f"T21_Projector_Bezel_{side}_{j}",(px,2.311,0.91),0.034,0.014,chrome,32)
        cylinder_y(f"T21_Projector_Lens_{side}_{j}",(px,2.322,0.91),0.023,0.012,projector,32)
    box(f"T21_DRL_{side}",(x,2.313,0.958),(0.285,0.012,0.009),projector,0.004)
    box(f"T21_Amber_Indicator_{side}",(side*0.785,2.306,0.91),(0.018,0.012,0.068),amber,0.006)

# Dedicated front three-quarter camera and a soft area key light.
cam_data = bpy.data.cameras.new("T21_Front_Review_Data")
cam = bpy.data.objects.new("T21_Front_Review",cam_data)
collection.objects.link(cam)
cam.location = (3.8,-9.0,2.15)
target = Vector((0.0,-10.93,0.82))
cam.rotation_euler = (target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler()
cam_data.lens, cam_data.clip_start, cam_data.clip_end = 55,0.05,100
created.append(cam.name)
light_data = bpy.data.lights.new("T21_Front_Softbox_Data","AREA")
light_data.energy, light_data.shape, light_data.size = 180,"DISK",2.4
light = bpy.data.objects.new("T21_Front_Softbox",light_data)
collection.objects.link(light)
light.location = (1.5,-9.4,2.8)
light.rotation_euler = (target-Vector(light.location)).to_track_quat("-Z","Y").to_euler()
created.append(light.name)

if len(created) != 30 or len(scene.objects) != base_count-len(removed)+len(created):
    raise RuntimeError(f"T21 count mismatch: base={base_count}, removed={len(removed)}, added={len(created)}, total={len(scene.objects)}")

report = {
    "stage":"T21_r1","input_model":"models/T20_silver_sedan_wheels_rebuilt.blend",
    "output_model":"models/T21_silver_sedan_front_refined.blend",
    "render":"renders/T21_silver_sedan_front_preview.png",
    "base_objects":base_count,"removed_objects":removed,"removed_count":len(removed),
    "added_objects":created,"added_count":len(created),"total_objects":len(scene.objects),
    "preserved":["T17_Front_Bumper","T17_Front_Plate","T17_Hood","T20_*_Tire","T20_*_RimLip","T20_*_Spoke"],
    "camera":cam.name,"geometry_validation_passed":True
}
REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
scene.camera = overview_camera
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T21 MODEL SAVED",json.dumps(report,ensure_ascii=False),flush=True)
scene.camera = cam
scene.render.filepath = str(RENDER)
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage = 1000,750,100
print("T21 FRONT RENDER START",flush=True)
bpy.ops.render.render(write_still=True)
scene.camera = overview_camera
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T21 RENDER SAVED",str(RENDER),flush=True)
print("T21 COMPLETED",flush=True)
