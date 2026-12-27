from pathlib import Path
from mathutils import Vector
import bpy, json, math

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Project root not found")
INPUT = ROOT / "models" / "T31_barrier_gate_refined.blend"
OUTPUT = ROOT / "models" / "T32_ETC_readers_refined.blend"
REPORT = ROOT / "logs" / "T32_ETC_readers_report.json"
RENDER = ROOT / "renders" / "T32_ETC_readers_preview.png"
if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Unexpected input blend: " + bpy.data.filepath)

required = ["ETC_Overhead_T03_Root", "ETC_Hanger_L", "ETC_Reader_L",
            "ETC_Reader_Face_L", "ETC_Hanger_R", "ETC_Reader_R",
            "ETC_Reader_Face_R"]
missing = [n for n in required if bpy.data.objects.get(n) is None]
if missing:
    raise RuntimeError("Existing ETC components missing: " + repr(missing))
if bpy.data.collections.get("T32_ETC_Details"):
    raise RuntimeError("T32 detail collection already exists")
if any(o.name.startswith("T32_ETC_") for o in bpy.data.objects):
    raise RuntimeError("T32 objects already exist; refusing duplicate run")

scene = bpy.context.scene
base_objects = len(scene.objects)
base_meshes = sum(o.type == "MESH" for o in scene.objects)
detail_col = bpy.data.collections.new("T32_ETC_Details")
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
    "dark": material("T32_ETC_Dark_Bezel", (0.025, 0.035, 0.045), 0.38, 0.3),
    "steel": material("T32_ETC_Brushed_Steel", (0.38, 0.43, 0.46), 0.82, 0.28),
    "green": material("T32_ETC_Green_Status", (0.035, 0.72, 0.16), 0.08, 0.22),
    "amber": material("T32_ETC_Amber_Status", (1.0, 0.31, 0.025), 0.08, 0.22)
}

def place(obj, name, mat):
    obj.name = name
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    detail_col.objects.link(obj)
    created.append(obj)
    return obj

def box(name, loc, dims, mat, bevel=0.004):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    place(o, name, mat)
    if bevel:
        b = o.modifiers.new("Soft_Edge", "BEVEL")
        b.width = min(bevel, min(dims) * 0.25)
        b.segments = 2
        o.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")
    return o

def cylinder(name, loc, radius, depth, mat, rotation=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=depth,
                                       location=loc, rotation=rotation)
    o = place(bpy.context.object, name, mat)
    b = o.modifiers.new("Machined_Edge", "BEVEL")
    b.width = min(0.0025, radius * 0.18, depth * 0.18)
    b.segments = 2
    o.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")
    return o

# Existing readers are at x=+/-0.95, y=-2.30, z=5.43; front faces point toward -Y.
for side, cx in (("L", -0.95), ("R", 0.95)):
    prefix = "T32_ETC_" + side + "_"
    fy, z = -2.522, 5.43
    # Four-piece bezel frames the original blue reader face without covering it.
    box(prefix + "Bezel_Top", (cx, fy, z + 0.053),
        (0.36, 0.022, 0.014), M["dark"])
    box(prefix + "Bezel_Bottom", (cx, fy, z - 0.053),
        (0.36, 0.022, 0.014), M["dark"])
    box(prefix + "Bezel_Left", (cx - 0.177, fy, z),
        (0.014, 0.022, 0.11), M["dark"])
    box(prefix + "Bezel_Right", (cx + 0.177, fy, z),
        (0.014, 0.022, 0.11), M["dark"])
    # Small metal fasteners sit at the four bezel corners.
    for i, (dx, dz) in enumerate(((-0.177, -0.053), (-0.177, 0.053),
                                  (0.177, -0.053), (0.177, 0.053))):
        cylinder(prefix + "Bezel_Bolt_%02d" % i,
                 (cx + dx, -2.541, z + dz), 0.008, 0.008, M["steel"])
    # Two status lenses on the right edge of the reader face.
    box(prefix + "Status_Amber", (cx + 0.207, -2.523, z + 0.022),
        (0.018, 0.014, 0.018), M["amber"], 0.003)
    box(prefix + "Status_Green", (cx + 0.207, -2.523, z - 0.022),
        (0.018, 0.014, 0.018), M["green"], 0.003)
    # A saddle joins the existing hanger to the reader housing; add a rear cable gland.
    box(prefix + "Hanger_Saddle", (cx, -2.30, 5.545),
        (0.18, 0.18, 0.04), M["steel"], 0.006)
    cylinder(prefix + "Rear_Cable_Gland", (cx + 0.17, -2.09, z),
             0.022, 0.04, M["dark"])

REPORT.parent.mkdir(parents=True, exist_ok=True)
RENDER.parent.mkdir(parents=True, exist_ok=True)
old_camera = scene.camera
old_render = (scene.render.filepath, scene.render.resolution_x, scene.render.resolution_y,
              scene.render.resolution_percentage, scene.render.image_settings.file_format)
old_samples = scene.cycles.samples if scene.render.engine == "CYCLES" else None
cam_data = bpy.data.cameras.new("T32_Temporary_ETC_Camera")
cam = bpy.data.objects.new("T32_Temporary_ETC_Camera", cam_data)
scene.collection.objects.link(cam)
render_ok, render_error = False, None
try:
    target = Vector((0.0, -2.36, 5.48))
    cam.location = Vector((3.6, -8.4, 7.25))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 4.4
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
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
model_saved = OUTPUT.is_file() and OUTPUT.stat().st_size > 0
report = {
    "stage": "T32_r1", "input_model": str(INPUT.relative_to(ROOT)),
    "output_model": str(OUTPUT.relative_to(ROOT)),
    "preview": str(RENDER.relative_to(ROOT)), "base_objects": base_objects,
    "added_objects": len(created), "added_mesh_objects": sum(o.type == "MESH" for o in created),
    "total_objects": total_objects, "total_mesh_objects": total_meshes,
    "created_names": [o.name for o in created], "render_ok": render_ok,
    "render_error": render_error, "model_saved": model_saved,
    "original_ETC_components_preserved": all(bpy.data.objects.get(n) for n in required),
    "validation_passed": (total_objects == base_objects + len(created)
                          and len(created) == 24 and render_ok and model_saved)
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("T32 RESULT", json.dumps({k: report[k] for k in
      ("added_objects", "total_objects", "total_mesh_objects", "render_ok",
       "model_saved", "validation_passed")}, ensure_ascii=False))
if not report["validation_passed"]:
    raise RuntimeError("T32 validation failed; inspect report and render")
