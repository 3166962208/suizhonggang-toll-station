"""T11 r1: detail the existing toll-booth operator console."""
from pathlib import Path
import bpy, json
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT / "models", ROOT / "renders", ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)
INPUT = MODELS / "T10_booth_counter_trim_fixed.blend"
OUTPUT = MODELS / "T11_booth_operator_console.blend"
RENDER = RENDERS / "T11_booth_operator_console_preview.png"
REPORT = LOGS / "T11_booth_operator_console_report.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T10_booth_counter_trim_fixed.blend")

scene = bpy.context.scene
original_camera = scene.camera
if original_camera is None:
    raise RuntimeError("Original overview camera missing")
base_count = len(scene.objects)
required = ["Booth_Interior_Monitor", "Booth_Interior_Desk", "Booth_Service_Glass"]
missing = [n for n in required if bpy.data.objects.get(n) is None]
if missing:
    raise RuntimeError("Missing required objects: " + ", ".join(missing))
if bpy.data.collections.get("18_T11_Operator_Console"):
    raise RuntimeError("T11 collection already exists; refusing duplicate run")
monitor, desk = bpy.data.objects["Booth_Interior_Monitor"], bpy.data.objects["Booth_Interior_Desk"]
if monitor.type != "MESH" or desk.type != "MESH":
    raise RuntimeError("Existing monitor or desk is not a mesh")

def bounds(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return {"xmin": min(p.x for p in pts), "xmax": max(p.x for p in pts),
            "ymin": min(p.y for p in pts), "ymax": max(p.y for p in pts),
            "zmin": min(p.z for p in pts), "zmax": max(p.z for p in pts)}
bpy.context.view_layer.update()
mb, db = bounds(monitor), bounds(desk)
mw, mh = mb["ymax"] - mb["ymin"], mb["zmax"] - mb["zmin"]
if mw < 0.15 or mh < 0.12:
    raise RuntimeError("Unexpected existing monitor dimensions")
desk_top, gap = db["zmax"], mb["zmin"] - db["zmax"]
if gap <= 0 or gap > 0.20:
    raise RuntimeError("Unexpected monitor-to-desk gap: %.3f" % gap)

collection = bpy.data.collections.new("18_T11_Operator_Console")
scene.collection.children.link(collection)
created = []

def material(name, color, metallic=0.0, roughness=0.4, emission=None):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1.0)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        raise RuntimeError("Principled BSDF missing: " + name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        socket = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        bsdf.inputs[socket].default_value = (*emission, 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 1.4
    return mat

BLACK = material("T11_Monitor_Bezel_Mat", (0.018, 0.023, 0.028), 0.12, 0.32)
SCREEN = material("T11_Monitor_Screen_Mat", (0.012, 0.055, 0.085), 0.05, 0.22, (0.025, 0.18, 0.30))
CYAN = material("T11_UI_Cyan_Mat", (0.04, 0.38, 0.62), 0, 0.3, (0.04, 0.42, 0.8))
GREEN = material("T11_UI_Green_Mat", (0.04, 0.38, 0.12), 0, 0.3, (0.08, 0.75, 0.18))
AMBER = material("T11_UI_Amber_Mat", (0.65, 0.28, 0.035), 0, 0.35, (0.9, 0.28, 0.025))
KEYS = material("T11_Keyboard_Mat", (0.10, 0.12, 0.13), 0.08, 0.48)
STEEL = material("T11_Monitor_Stand_Mat", (0.38, 0.42, 0.44), 0.68, 0.3)
FACES = [(0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)]

def box(name, loc, size, mat, bevel=0.0):
    hx, hy, hz = (v * 0.5 for v in size)
    verts = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
             (-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], FACES)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = loc
    obj["generated_by"] = "T11_r1"
    if bevel:
        mod = obj.modifiers.new("Small_Edge_Radius", "BEVEL")
        mod.width, mod.segments = bevel, 2
        obj.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")
    created.append(obj)
    return obj

# The existing monitor faces +X; fit the new bezel and screen to its measured bounds.
mx, my = (mb["xmin"] + mb["xmax"]) / 2, (mb["ymin"] + mb["ymax"]) / 2
mz, front = (mb["zmin"] + mb["zmax"]) / 2, mb["xmax"]
by, bz = min(0.245, mw * 0.90), min(0.185, mh * 0.86)
sy, sz = by * 0.84, bz * 0.78
box("T11_Monitor_Bezel", (front + 0.002, my, mz), (0.012, by, bz), BLACK, 0.004)
box("T11_Monitor_Display", (front + 0.008, my, mz), (0.004, sy, sz), SCREEN, 0.001)
ui_x = front + 0.010
box("T11_UI_Header", (ui_x, my, mz + sz * 0.32), (0.003, sy * 0.72, 0.007), CYAN)
box("T11_UI_Status_Row_01", (ui_x, my - 0.025, mz + 0.005), (0.003, 0.115, 0.006), GREEN)
box("T11_UI_Status_Row_02", (ui_x, my - 0.018, mz - 0.025), (0.003, 0.145, 0.006), CYAN)
box("T11_UI_Status_Row_03", (ui_x, my - 0.040, mz - 0.052), (0.003, 0.090, 0.006), AMBER)
box("T11_UI_Ready_Indicator", (ui_x, my + sy * 0.35, mz - 0.052), (0.003, 0.016, 0.016), GREEN)

# A short support joins the existing monitor to the measured desk top.
box("T11_Monitor_Stand_Base", (mx, my, desk_top + 0.008), (0.10, 0.060, 0.016), STEEL, 0.004)
box("T11_Monitor_Stand_Post", (mx, my, (desk_top + mb["zmin"]) / 2),
    (0.035, 0.035, max(0.025, gap - 0.012)), STEEL, 0.003)

# Place the keyboard and mouse within the existing desk footprint.
dx, dy = (db["xmin"] + db["xmax"]) / 2, (db["ymin"] + db["ymax"]) / 2
kx, ky = dx + 0.04, dy + 0.02
if kx - 0.11 < db["xmin"] or kx + 0.11 > db["xmax"] or ky - 0.17 < db["ymin"] or ky + 0.17 > db["ymax"]:
    raise RuntimeError("Keyboard exceeds desk bounds")
box("T11_Keyboard_Base", (kx, ky, desk_top + 0.012), (0.22, 0.34, 0.018), BLACK, 0.006)
for i, offset in enumerate((-0.055, 0.0, 0.055), 1):
    box("T11_Keyboard_Key_Row_%02d" % i, (kx + offset, ky, desk_top + 0.025),
        (0.028, 0.295, 0.006), KEYS, 0.001)
mouse_x, mouse_y = dx + 0.17, dy + 0.20
box("T11_Mouse_Body", (mouse_x, mouse_y, desk_top + 0.014), (0.085, 0.065, 0.026), BLACK, 0.012)
box("T11_Mouse_Wheel", (mouse_x + 0.002, mouse_y - 0.004, desk_top + 0.029),
    (0.008, 0.012, 0.004), STEEL)

# Interior camera sits just inside the service window and faces the monitor.
camera_data = bpy.data.cameras.new("T11_Interior_Review_Data")
camera = bpy.data.objects.new("T11_Interior_Review", camera_data)
collection.objects.link(camera)
camera.location = (-1.99, -3.48, 1.82)
target = Vector((-2.47, -3.43, 1.49))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
camera_data.lens, camera_data.clip_start, camera_data.clip_end = 28, 0.02, 10
camera["review_only"] = True
scene.render.filepath = str(RENDER)
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x, scene.render.resolution_y = 900, 675
scene.render.resolution_percentage = 100

report = {
    "stage": "T11_r1", "input_model": "models/T10_booth_counter_trim_fixed.blend",
    "output_model": "models/T11_booth_operator_console.blend",
    "render": "renders/T11_booth_operator_console_preview.png",
    "base_objects": base_count, "added_mesh_objects": len(created),
    "added_camera_objects": 1, "added_names": [o.name for o in created] + [camera.name],
    "total_objects": len(scene.objects), "monitor_bounds": mb, "desk_bounds": db,
    "monitor_to_desk_gap_m": gap, "camera_location": list(camera.location),
    "camera_target": list(target), "geometry_validation_passed": True
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
scene.camera = original_camera
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T11 MODEL SAVED", json.dumps(report, ensure_ascii=False), flush=True)
scene.camera = camera
print("T11 INTERIOR RENDER START", flush=True)
bpy.ops.render.render(write_still=True)
scene.camera = original_camera
print("T11 RENDER SAVED", str(RENDER), flush=True)
print("T11 COMPLETED", flush=True)
