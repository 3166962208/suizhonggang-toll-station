from pathlib import Path
from mathutils import Vector
import bpy, json, math

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Project root not found")
INPUT = ROOT / "models" / "T29_silver_sedan_materials_refined.blend"
OUTPUT = ROOT / "models" / "T31_barrier_gate_refined.blend"
REPORT = ROOT / "logs" / "T31_barrier_gate_report.json"
RENDER = ROOT / "renders" / "T31_barrier_gate_preview.png"
if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Unexpected input blend: " + bpy.data.filepath)

required = ["Barrier_T03_Root", "Barrier_Motor_Pedestal", "Barrier_Motor_Cap",
            "Barrier_Hinge", "Barrier_Arm_White", "Barrier_Arm_End_Cap"]
missing = [n for n in required if bpy.data.objects.get(n) is None]
if missing:
    raise RuntimeError("Existing barrier components missing: " + repr(missing))
if bpy.data.collections.get("T31_Barrier_Details"):
    raise RuntimeError("T31 detail collection already exists")
if any(o.name.startswith("T31_Barrier_") for o in bpy.data.objects):
    raise RuntimeError("T31 objects already exist; refusing duplicate run")

scene = bpy.context.scene
base_objects, base_meshes = len(scene.objects), sum(o.type == "MESH" for o in scene.objects)
detail_col = bpy.data.collections.new("T31_Barrier_Details")
scene.collection.children.link(detail_col)
created = []

def material(name, color, metallic=0.0, roughness=0.42):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m

M = {
    "dark": material("T31_Barrier_Dark_Enamel", (0.045, 0.055, 0.06), 0.42),
    "steel": material("T31_Barrier_Galvanized_Steel", (0.34, 0.39, 0.41), 0.78, 0.3),
    "rubber": material("T31_Barrier_Rubber", (0.018, 0.022, 0.025), 0.0, 0.72),
    "amber": material("T31_Barrier_Amber_Lens", (1.0, 0.24, 0.015), 0.08, 0.24),
    "green": material("T31_Barrier_Green_Lens", (0.025, 0.72, 0.12), 0.05, 0.24)
}

def place(obj, name, mat):
    obj.name = name
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    detail_col.objects.link(obj)
    created.append(obj)
    return obj

def box(name, loc, dims, mat, bevel=0.008):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    place(o, name, mat)
    if bevel:
        b = o.modifiers.new("Edge_Radius", "BEVEL")
        b.width = min(bevel, min(dims) * 0.28)
        b.segments = 3
        o.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")
    return o

def cylinder(name, loc, radius, depth, mat, rotation=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth,
                                       location=loc, rotation=rotation)
    o = place(bpy.context.object, name, mat)
    b = o.modifiers.new("Machined_Edge", "BEVEL")
    b.width = min(0.006, radius * 0.18, depth * 0.18)
    b.segments = 2
    o.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")
    return o

# Existing T03 barrier: motor cabinet at (-2.5, 3.2), pivot at (-2.16, 3.2, 1.12).
# Add details only; do not move, replace, or duplicate the original arm and cabinet.
box("T31_Barrier_Base_Skirt", (-2.5, 3.2, 0.30), (0.62, 0.76, 0.10), M["rubber"], 0.025)
box("T31_Barrier_Service_Door_Frame", (-2.5, 2.815, 0.86), (0.40, 0.05, 0.66), M["steel"], 0.018)
box("T31_Barrier_Service_Door", (-2.5, 2.782, 0.86), (0.33, 0.018, 0.56), M["dark"], 0.012)
box("T31_Barrier_Door_Handle", (-2.5, 2.765, 0.84), (0.12, 0.016, 0.028), M["steel"], 0.006)
cylinder("T31_Barrier_Door_Lock", (-2.36, 2.765, 0.86), 0.025, 0.018, M["steel"])
for i, (x, z) in enumerate([(-2.65, 0.62), (-2.35, 0.62), (-2.65, 1.10), (-2.35, 1.10)]):
    cylinder("T31_Barrier_Door_Bolt_%02d" % i, (x, 2.765, z), 0.014, 0.018, M["steel"])

box("T31_Barrier_Vent_Backplate", (-2.799, 3.2, 0.76), (0.018, 0.38, 0.25), M["dark"], 0.006)
for i in range(5):
    box("T31_Barrier_Vent_Slot_%02d" % i,
        (-2.812, 3.2, 0.68 + i * 0.04), (0.012, 0.29, 0.012), M["steel"], 0.003)

box("T31_Barrier_Status_Panel", (-2.5, 2.815, 1.285), (0.28, 0.05, 0.12), M["dark"], 0.012)
box("T31_Barrier_Amber_Indicator", (-2.56, 2.782, 1.285), (0.045, 0.018, 0.052), M["amber"], 0.008)
box("T31_Barrier_Green_Indicator", (-2.44, 2.782, 1.285), (0.045, 0.018, 0.052), M["green"], 0.008)

cylinder("T31_Barrier_Hinge_Axle", (-2.16, 3.2, 1.12), 0.058, 0.44, M["steel"])
cylinder("T31_Barrier_Hinge_Flange_L", (-2.16, 2.99, 1.12), 0.125, 0.035, M["dark"])
cylinder("T31_Barrier_Hinge_Flange_R", (-2.16, 3.41, 1.12), 0.125, 0.035, M["dark"])
box("T31_Barrier_Arm_Collar", (-2.08, 3.2, 1.12), (0.20, 0.14, 0.12), M["rubber"], 0.018)

# Render a close-up for review, then remove the temporary camera before saving the model.
REPORT.parent.mkdir(parents=True, exist_ok=True)
RENDER.parent.mkdir(parents=True, exist_ok=True)
old_camera = scene.camera
old_render = (scene.render.filepath, scene.render.resolution_x, scene.render.resolution_y,
              scene.render.resolution_percentage, scene.render.image_settings.file_format)
old_samples = scene.cycles.samples if scene.render.engine == "CYCLES" else None
cam_data = bpy.data.cameras.new("T31_Temporary_Barrier_Camera")
cam = bpy.data.objects.new("T31_Temporary_Barrier_Camera", cam_data)
scene.collection.objects.link(cam)
render_ok, render_error = False, None
try:
    target = Vector((-0.45, 3.2, 1.02))
    cam.location = Vector((-5.8, -2.6, 3.15))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 7.0
    scene.camera = cam
    scene.render.filepath = str(RENDER)
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x, scene.render.resolution_y = 1200, 800
    scene.render.resolution_percentage = 75
    if old_samples is not None:
        scene.cycles.samples = min(old_samples, 24)
    bpy.ops.render.render(write_still=True)
    render_ok = RENDER.is_file() and RENDER.stat().st_size > 0
except Exception as exc:
    render_error = repr(exc)
finally:
    scene.camera = old_camera
    (scene.render.filepath, scene.render.resolution_x, scene.render.resolution_y,
     scene.render.resolution_percentage, scene.render.image_settings.file_format) = old_render
    if old_samples is not None:
        scene.cycles.samples = old_samples
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data)

total_objects = len(scene.objects)
total_meshes = sum(o.type == "MESH" for o in scene.objects)
model_saved = False
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
model_saved = OUTPUT.is_file() and OUTPUT.stat().st_size > 0
report = {
    "stage": "T31_r1", "input_model": str(INPUT.relative_to(ROOT)),
    "output_model": str(OUTPUT.relative_to(ROOT)),
    "preview": str(RENDER.relative_to(ROOT)), "base_objects": base_objects,
    "added_objects": len(created), "added_mesh_objects": sum(o.type == "MESH" for o in created),
    "total_objects": total_objects, "total_mesh_objects": total_meshes,
    "created_names": [o.name for o in created], "render_ok": render_ok,
    "render_error": render_error, "model_saved": model_saved,
    "original_barrier_components_preserved": all(bpy.data.objects.get(n) for n in required),
    "validation_passed": (total_objects == base_objects + len(created)
                          and len(created) == 22 and render_ok and model_saved)
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("T31 RESULT", json.dumps({k: report[k] for k in
      ("added_objects", "total_objects", "total_mesh_objects", "render_ok",
       "model_saved", "validation_passed")}, ensure_ascii=False))
if not report["validation_passed"]:
    raise RuntimeError("T31 validation failed; inspect report and render")
