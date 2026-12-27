"""T18 r1: replace only the four sedan wheel rims with a detailed 5-pair alloy design."""
from pathlib import Path
import bpy, bmesh, json, math
SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None: raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT/"models", ROOT/"renders", ROOT/"logs"
for folder in (MODELS, RENDERS, LOGS): folder.mkdir(parents=True, exist_ok=True)
INPUT = MODELS/"T17_silver_sedan_prototype.blend"
OUTPUT = MODELS/"T18_silver_sedan_wheels_refined.blend"
RENDER = RENDERS/"T18_silver_sedan_wheels_preview.png"
REPORT = LOGS/"T18_silver_sedan_wheels_report.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T17_silver_sedan_prototype.blend")
scene = bpy.context.scene
base_count = len(scene.objects)
root = bpy.data.objects.get("T17_Silver_Sedan_Root")
review_camera = bpy.data.objects.get("T17_Vehicle_Review")
overview_camera = scene.camera
if root is None or review_camera is None or review_camera.type != "CAMERA":
    raise RuntimeError("T17 vehicle root or review camera missing")
sides = (-1, 1)
axles = (("Front", 1.36), ("Rear", -1.36))
required = [
    "T17_Body_Shell", "T17_Cabin_Shell",
    "T17_Front_Tire_-1", "T17_Front_Rim_-1", "T17_Front_Hub_-1",
    "T17_Front_Tire_1", "T17_Front_Rim_1", "T17_Front_Hub_1",
    "T17_Rear_Tire_-1", "T17_Rear_Rim_-1", "T17_Rear_Hub_-1",
    "T17_Rear_Tire_1", "T17_Rear_Rim_1", "T17_Rear_Hub_1"
]
missing = [name for name in required if bpy.data.objects.get(name) is None]
if missing: raise RuntimeError("T17 actual-name validation failed: " + ", ".join(missing))
if len(required) != 14: raise RuntimeError("Unexpected required-object list")
if bpy.data.collections.get("31_T18_Wheel_Refinement"):
    raise RuntimeError("T18 collection already exists; refusing duplicate run")
collection = bpy.data.collections.new("31_T18_Wheel_Refinement")
scene.collection.children.link(collection)
def material(name, color, roughness, metallic):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat
alloy = material("T18_Aluminium_Alloy", (0.62,0.66,0.70), 0.22, 0.88)
dark = material("T18_Brake_Rotor_Metal", (0.105,0.12,0.135), 0.42, 0.72)
rubber = material("T18_Rim_Inner_Dark", (0.025,0.03,0.035), 0.5, 0.18)
created, removed = [], []
def finish_mesh(name, verts, faces, mat, loc, bevel=0.0):
    mesh = bpy.data.meshes.new(name+"_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.parent = root
    obj.location = loc
    if bevel:
        mod = obj.modifiers.new("Machined_Edge_Radius", "BEVEL")
        mod.width, mod.segments = bevel, 2
        obj.modifiers.new("Weighted_Surface_Normals", "WEIGHTED_NORMAL")
    obj["generated_by"] = "T18_r1"
    obj["wheel_refinement"] = True
    created.append(obj.name)
    return obj

def cylinder(name, radius, depth, mat, loc, sides_count=40, bevel=0.0):
    verts = []
    for x in (-depth/2, depth/2):
        for i in range(sides_count):
            a = 2*math.pi*i/sides_count
            verts.append((x, radius*math.cos(a), radius*math.sin(a)))
    faces = [(i,(i+1)%sides_count,(i+1)%sides_count+sides_count,i+sides_count) for i in range(sides_count)]
    faces += [tuple(reversed(range(sides_count))), tuple(range(sides_count,2*sides_count))]
    return finish_mesh(name, verts, faces, mat, loc, bevel)

def annular_rim(name, outer_r, inner_r, depth, mat, loc, segments=48):
    verts = []
    for x in (-depth/2, depth/2):
        for radius in (outer_r, inner_r):
            for i in range(segments):
                a = 2*math.pi*i/segments
                verts.append((x, radius*math.cos(a), radius*math.sin(a)))
    def idx(layer, ring, i): return layer*2*segments + ring*segments + (i % segments)
    faces = []
    for i in range(segments):
        j = i+1
        faces += [
            (idx(1,0,i),idx(1,0,j),idx(1,1,j),idx(1,1,i)),
            (idx(0,1,i),idx(0,1,j),idx(0,0,j),idx(0,0,i)),
            (idx(0,0,i),idx(0,0,j),idx(1,0,j),idx(1,0,i)),
            (idx(0,1,j),idx(0,1,i),idx(1,1,i),idx(1,1,j))]
    return finish_mesh(name, verts, faces, mat, loc, 0.003)

def spoke(name, angle, mat, loc, side):
    r0, r1, half_w, half_d = 0.068, 0.202, 0.010, 0.008
    radial = (math.cos(angle), math.sin(angle))
    tangent = (-math.sin(angle), math.cos(angle))
    points = []
    for radius, sign_w in ((r0,-1),(r1,-0.72),(r1,0.72),(r0,1)):
        y = radial[0]*radius + tangent[0]*half_w*sign_w
        z = radial[1]*radius + tangent[1]*half_w*sign_w
        points.append((y,z))
    verts = [(-half_d,y,z) for y,z in points] + [(half_d,y,z) for y,z in points]
    faces = [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    obj = finish_mesh(name, verts, faces, mat, loc, 0.003)
    obj.location.x += side*0.0
    return obj

for axle, y in axles:
    for side in sides:
        tire = bpy.data.objects[f"T17_{axle}_Tire_{side}"]
        x, wheel_y, z = tire.location
        old_names = [f"T17_{axle}_Rim_{side}", f"T17_{axle}_Hub_{side}"]
        for name in old_names:
            bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
            removed.append(name)

        # Annular alloy rim and dark rotor remain within the original tire envelope.
        annular_rim(f"T18_{axle}_Alloy_Rim_{side}", 0.238, 0.151, 0.045, alloy,
                    (x+side*0.112, wheel_y, z))
        cylinder(f"T18_{axle}_Brake_Rotor_{side}", 0.145, 0.012, dark,
                 (x+side*0.112, wheel_y, z), 48, 0.002)

        # Ten tapered spokes form five paired branches; all coordinates are wheel-local.
        spoke_x = x+side*0.139
        for i in range(10):
            angle = 2*math.pi*i/10 + (0.10 if i%2 else -0.10)
            spoke(f"T18_{axle}_Spoke_{side}_{i:02d}", angle, alloy,
                  (spoke_x, wheel_y, z), side)

        cylinder(f"T18_{axle}_Hub_Base_{side}", 0.082, 0.026, rubber,
                 (x+side*0.143, wheel_y, z), 40, 0.004)
        cylinder(f"T18_{axle}_Center_Cap_{side}", 0.052, 0.025, alloy,
                 (x+side*0.151, wheel_y, z), 40, 0.005)
        for i in range(5):
            angle = 2*math.pi*i/5
            lug_y = wheel_y + math.cos(angle)*0.067
            lug_z = z + math.sin(angle)*0.067
            cylinder(f"T18_{axle}_Lug_{side}_{i}", 0.012, 0.014, alloy,
                     (x+side*0.148, lug_y, lug_z), 12, 0.002)

        bpy.ops.mesh.primitive_torus_add(
            major_segments=48, minor_segments=12, major_radius=0.226, minor_radius=0.009,
            location=(x+side*0.125, wheel_y, z), rotation=(0,math.pi/2,0))
        lip = bpy.context.object
        lip.name = f"T18_{axle}_Rim_Lip_{side}"
        for old_collection in list(lip.users_collection): old_collection.objects.unlink(lip)
        collection.objects.link(lip)
        lip.parent = root
        lip.location = (x+side*0.125, wheel_y, z)
        lip.data.materials.append(alloy)
        lip["generated_by"], lip["wheel_refinement"] = "T18_r1", True
        created.append(lip.name)

if len(removed) != 8 or len(created) != 80:
    raise RuntimeError(f"Unexpected wheel replacement counts: removed={len(removed)}, added={len(created)}")
if len(scene.objects) != base_count - len(removed) + len(created):
    raise RuntimeError("Unexpected T18 scene object count")
if any(bpy.data.objects[f"T17_{axle}_Tire_{side}"] is None for axle,_ in axles for side in sides):
    raise RuntimeError("An original tire was unexpectedly removed")

report = {
    "stage":"T18_r1", "input_model":"models/T17_silver_sedan_prototype.blend",
    "output_model":"models/T18_silver_sedan_wheels_refined.blend",
    "render":"renders/T18_silver_sedan_wheels_preview.png",
    "required_actual_names":required, "base_objects":base_count,
    "preserved_tires":[f"T17_{a}_Tire_{s}" for a,_ in axles for s in sides],
    "removed_objects":removed, "removed_count":len(removed),
    "added_objects":created, "added_count":len(created),
    "total_objects":len(scene.objects), "wheels_refined":4,
    "design":"annular alloy rim, dark brake rotor, paired ten-spoke pattern, hub, five lug nuts and rim lip",
    "review_camera":review_camera.name, "geometry_validation_passed":True
}
REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

scene.render.filepath = str(RENDER)
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x, scene.render.resolution_y = 900, 675
scene.render.resolution_percentage = 100
scene.camera = overview_camera
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T18 MODEL SAVED",json.dumps(report,ensure_ascii=False),flush=True)
try:
    scene.camera = review_camera
    print("T18 WHEEL RENDER START",flush=True)
    bpy.ops.render.render(write_still=True)
finally:
    scene.camera = overview_camera
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T18 RENDER SAVED",str(RENDER),flush=True)
print("T18 COMPLETED",flush=True)
