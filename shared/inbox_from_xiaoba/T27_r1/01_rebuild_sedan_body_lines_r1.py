"""T27 r1: correct T23 body lines using T17 world-space geometry."""
from pathlib import Path
import bpy, json
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")
INPUT = ROOT / "models" / "T26_silver_sedan_window_frames.blend"
OUTPUT = ROOT / "models" / "T27_silver_sedan_body_lines_corrected.blend"
REPORT = ROOT / "logs" / "T27_silver_sedan_body_lines_report.json"
if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T26_silver_sedan_window_frames.blend")

OLD = [
    "T23_FrontDoor_Gap_L", "T23_RearDoor_Gap_L", "T23_HoodSide_Gap_L",
    "T23_B_Pillar_L", "T23_FrontHandle_L", "T23_RearHandle_L",
    "T23_FrontDoor_Gap_R", "T23_RearDoor_Gap_R", "T23_HoodSide_Gap_R",
    "T23_B_Pillar_R", "T23_FrontHandle_R", "T23_RearHandle_R",
    "T23_Hood_Front_Gap", "T23_Trunk_Gap"
]
SOURCES = [
    "T17_Body_Shell", "T17_Hood", "T17_Trunk_Lid",
    "T17_Front_Bumper", "T17_Rear_Bumper",
    "T17_A_Pillar_-1", "T17_B_Pillar_-1", "T17_B_Pillar_1",
    "T17_Front_Side_Window_-1", "T17_Rear_Side_Window_-1",
    "T17_Door_Handle_-1_0.18", "T17_Door_Handle_-1_-0.66",
    "T17_Door_Handle_1_0.18", "T17_Door_Handle_1_-0.66"
]
for name in OLD + SOURCES:
    if bpy.data.objects.get(name) is None:
        raise RuntimeError("Missing required object: " + name)

def bounds(obj):
    pts = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
    return {axis: (min(getattr(p, axis) for p in pts),
                   max(getattr(p, axis) for p in pts))
            for axis in ("x", "y", "z")}

src = {name: bounds(bpy.data.objects[name]) for name in SOURCES}
base_count = len(bpy.context.scene.objects)
if base_count != 490:
    raise RuntimeError("Unexpected T26 object count: " + str(base_count))

for name in OLD:
    bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
collection = bpy.data.collections.get("36_T23_Body_Lines")
if collection is None:
    collection = bpy.data.collections.new("36_T23_Body_Lines")
    bpy.context.scene.collection.children.link(collection)

def get_material(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

gap_mat = get_material("T23_Gap_Black", (0.012, 0.016, 0.020), 0.05, 0.55)
pillar_mat = get_material("T23_BTrim_Black", (0.025, 0.030, 0.036), 0.12, 0.38)
handle_mat = get_material("T23_Handle_Silver", (0.62, 0.67, 0.72), 0.72, 0.25)

created = []

def add_box(name, center, size, mat):
    x, y, z = center
    hx, hy, hz = (v / 2.0 for v in size)
    verts = [(x-hx,y-hy,z-hz),(x+hx,y-hy,z-hz),
             (x+hx,y+hy,z-hz),(x-hx,y+hy,z-hz),
             (x-hx,y-hy,z+hz),(x+hx,y-hy,z+hz),
             (x+hx,y+hy,z+hz),(x-hx,y+hy,z+hz)]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),
             (1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj["generated_by"] = "T27_r1"
    obj["coordinate_space"] = "world"
    created.append(obj)
    return obj

body, hood, trunk = (src[n] for n in ("T17_Body_Shell","T17_Hood","T17_Trunk_Lid"))
front_bumper, rear_bumper = (src[n] for n in ("T17_Front_Bumper","T17_Rear_Bumper"))
side_x = max(abs(body["x"][0]), abs(body["x"][1])) + 0.006
front_gap_y = src["T17_A_Pillar_-1"]["y"][0]
rear_gap_y = src["T17_Rear_Side_Window_-1"]["y"][0]
created = []

for suffix, sign in (("-1", -1), ("1", 1)):
    add_box("T23_FrontDoor_Gap_" + ("L" if sign < 0 else "R"),
            (sign*side_x, front_gap_y, 1.0), (0.012,0.015,0.62), gap_mat)
    add_box("T23_RearDoor_Gap_" + ("L" if sign < 0 else "R"),
            (sign*side_x, rear_gap_y, 1.0), (0.012,0.015,0.62), gap_mat)

    pillar = src["T17_B_Pillar_" + suffix]
    pillar_x = max(abs(pillar["x"][0]),abs(pillar["x"][1])) + 0.009
    pillar_y = sum(pillar["y"]) / 2.0
    pillar_z0, pillar_z1 = pillar["z"][0]+0.015, pillar["z"][1]-0.015
    add_box("T23_B_Pillar_" + ("L" if sign < 0 else "R"),
            (sign*pillar_x,pillar_y,(pillar_z0+pillar_z1)/2),
            (0.018,0.055,pillar_z1-pillar_z0), pillar_mat)

    for label, handle_name in (
        ("Front", "T17_Door_Handle_" + suffix + "_0.18"),
        ("Rear", "T17_Door_Handle_" + suffix + "_-0.66")
    ):
        hb = src[handle_name]
        outer_x = max(abs(hb["x"][0]),abs(hb["x"][1])) + 0.009
        hy, hz = sum(hb["y"])/2, sum(hb["z"])/2
        add_box("T23_" + label + "Handle_" + ("L" if sign < 0 else "R"),
                (sign*outer_x,hy,hz), (0.018,hb["y"][1]-hb["y"][0]-0.02,0.026),
                handle_mat)

hood_x = max(abs(hood["x"][0]),abs(hood["x"][1]))
hood_y = sum(hood["y"])/2
hood_len = hood["y"][1]-hood["y"][0]-0.06
for suffix, sign in (("L",-1),("R",1)):
    add_box("T23_HoodSide_Gap_" + suffix,
            (sign*(hood_x+0.003),hood_y,hood["z"][1]-0.002),
            (0.012,hood_len,0.012),gap_mat)

front_edge_y = (hood["y"][1] + front_bumper["y"][0]) / 2
add_box("T23_Hood_Front_Gap",(0,front_edge_y,hood["z"][1]-0.006),
        (hood["x"][1]-hood["x"][0]-0.10,0.012,0.012),gap_mat)
trunk_edge_y = (trunk["y"][0] + rear_bumper["y"][1]) / 2
add_box("T23_Trunk_Gap",(0,trunk_edge_y,trunk["z"][1]+0.006),
        (trunk["x"][1]-trunk["x"][0]-0.10,0.012,0.012),gap_mat)

names = [o.name for o in created]
expected = set(OLD)
actual = {n for n in names}
if len(names) != 14 or actual != expected:
    raise RuntimeError("T27 object-name/count validation failed")
if len(bpy.context.scene.objects) != base_count:
    raise RuntimeError("T27 scene object count changed unexpectedly")
if any(o.parent is not None for o in created):
    raise RuntimeError("T27 world-space geometry must remain unparented")
new_bounds = {o.name: bounds(o) for o in created}
if any(b["y"][0] < -15.6 or b["y"][1] > -10.7 for b in new_bounds.values()):
    raise RuntimeError("T27 geometry remains outside vehicle longitudinal bounds")

scene = bpy.context.scene
old_camera = scene.camera
if old_camera is None:
    raise RuntimeError("Review camera missing")
old_render = (scene.render.filepath,scene.render.resolution_x,
              scene.render.resolution_y,scene.render.resolution_percentage,
              scene.render.image_settings.file_format)
cam_data = bpy.data.cameras.new("T27_Temporary_Review_Camera")
cam = bpy.data.objects.new("T27_Temporary_Review_Camera",cam_data)
scene.collection.objects.link(cam)
cam_data.lens = 52
views = [
    ("T27_sedan_side_detail.png",(7.5,-13.2,2.35),(0,-13.2,1.05)),
    ("T27_sedan_front_three_quarter.png",(4.8,-7.7,2.8),(0,-11.7,0.95)),
    ("T27_sedan_rear_three_quarter.png",(4.8,-18.3,2.8),(0,-14.9,0.95))
]
render_dir = ROOT / "renders"
render_dir.mkdir(parents=True,exist_ok=True)
scene.camera = cam
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x,scene.render.resolution_y = 1400,900
scene.render.resolution_percentage = 85
for filename, location, target in views:
    cam.location = location
    cam.rotation_euler = (Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath = str(render_dir / filename)
    bpy.ops.render.render(write_still=True)
scene.camera = old_camera
scene.render.filepath,scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,scene.render.image_settings.file_format = old_render
bpy.data.objects.remove(cam,do_unlink=True)
bpy.data.cameras.remove(cam_data)

OUTPUT.parent.mkdir(parents=True,exist_ok=True)
REPORT.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
report = {
    "stage":"T27_r1","input_model":str(INPUT.relative_to(ROOT)),
    "output_model":str(OUTPUT.relative_to(ROOT)),
    "base_objects":base_count,"removed_count":len(OLD),"added_count":len(created),
    "total_objects":len(bpy.context.scene.objects),"recreated_objects":names,
    "source_bounds_world":{k:{a:list(v) for a,v in b.items()} for k,b in src.items()},
    "new_bounds_world":{k:{a:list(v) for a,v in b.items()} for k,b in new_bounds.items()},
    "renders":[str((render_dir/n).relative_to(ROOT)) for n,_,_ in views],
    "validation_passed":len(created)==14 and len(bpy.context.scene.objects)==490
}
if not report["validation_passed"]:
    raise RuntimeError("T27 final validation failed")
REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T27 COMPLETED",json.dumps(report,ensure_ascii=False))
