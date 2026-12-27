from pathlib import Path
from mathutils import Vector
import bpy, json, math

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Project root not found")
INPUT = ROOT / "models" / "T32_ETC_readers_refined.blend"
OUTPUT = ROOT / "models" / "T33_lpr_camera_refined.blend"
REPORT = ROOT / "logs" / "T33_lpr_camera_report.json"
RENDER = ROOT / "renders" / "T33_lpr_camera_preview.png"
if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Unexpected input blend: " + bpy.data.filepath)

required = ["LPRCamera_T03_Root", "LPR_Pole", "LPR_Camera_Bracket",
            "LPR_Camera_Housing", "LPR_Camera_Lens", "LPR_Flash_Housing"]
missing = [n for n in required if bpy.data.objects.get(n) is None]
if missing:
    raise RuntimeError("Existing LPR components missing: " + repr(missing))
if bpy.data.collections.get("T33_LPR_Details") or any(
        o.name.startswith("T33_LPR_") for o in bpy.data.objects):
    raise RuntimeError("T33 detail objects already exist; refusing duplicate run")

scene = bpy.context.scene
base_objects = len(scene.objects)
detail_col = bpy.data.collections.new("T33_LPR_Details")
scene.collection.children.link(detail_col)
created = []

def material(name, color, metallic=0.0, roughness=0.35, emission=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 1.8
    return m

M = {
    "dark": material("T33_LPR_Matte_Black", (0.018, 0.024, 0.03), 0.32),
    "steel": material("T33_LPR_Brushed_Aluminium", (0.48, 0.53, 0.56), 0.82),
    "glass": material("T33_LPR_Optical_Glass", (0.035, 0.11, 0.16), 0.18, 0.16),
    "white": material("T33_LPR_Flash_Diffuser", (0.78, 0.86, 0.92), 0.12, 0.2),
    "led": material("T33_LPR_Flash_LED", (0.72, 0.88, 1.0), 0.0, 0.18, (0.55, 0.78, 1.0))
}

def place(obj, name, mat):
    obj.name = name
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    detail_col.objects.link(obj)
    created.append(obj)
    return obj

def box(name, loc, dims, mat, bevel=0.003):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    place(o, name, mat)
    if bevel:
        b = o.modifiers.new("Rounded_Edge", "BEVEL")
        b.width = min(bevel, min(dims) * 0.22)
        b.segments = 2
        o.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")
    return o

def cylinder(name, loc, radius, depth, mat, rotation=(0, math.pi / 2, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=depth,
                                       location=loc, rotation=rotation)
    o = place(bpy.context.object, name, mat)
    b = o.modifiers.new("Machined_Edge", "BEVEL")
    b.width = min(0.002, radius * 0.18, depth * 0.18)
    b.segments = 2
    o.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")
    return o

def tube(name, start, end, radius, mat):
    a, b = Vector(start), Vector(end)
    d = b - a
    return cylinder(name, (a + b) * 0.5, radius, d.length, mat,
                    d.to_track_quat("Z", "Y").to_euler())

# T30 world bounds: housing center (2.61,-1.80,4.62), lens faces -X.
cx, cy, cz = 2.61, -1.80, 4.62
for name, loc, dims in (
    ("Bezel_Top", (2.425, cy, 4.696), (0.022, 0.174, 0.012)),
    ("Bezel_Bottom", (2.425, cy, 4.544), (0.022, 0.174, 0.012)),
    ("Bezel_Left", (2.425, -1.875, cz), (0.022, 0.012, 0.14)),
    ("Bezel_Right", (2.425, -1.725, cz), (0.022, 0.012, 0.14))
):
    box("T33_LPR_" + name, loc, dims, M["steel"], 0.002)

bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=12,
    location=(2.414, cy, cz), major_radius=0.063, minor_radius=0.008,
    rotation=(0, math.pi / 2, 0))
place(bpy.context.object, "T33_LPR_Lens_Retaining_Ring", M["dark"])

for i, (yy, zz) in enumerate(((-1.875, 4.544), (-1.875, 4.696),
                               (-1.725, 4.544), (-1.725, 4.696))):
    cylinder("T33_LPR_Face_Screw_%02d" % i, (2.411, yy, zz),
             0.0065, 0.006, M["steel"])

box("T33_LPR_Upper_Sunshade", (2.44, cy, 4.735),
    (0.16, 0.25, 0.022), M["dark"], 0.006)
box("T33_LPR_Lower_Drip_Shield", (2.46, cy, 4.516),
    (0.12, 0.22, 0.018), M["steel"], 0.004)

for i, z in enumerate((4.565, 4.590, 4.615, 4.640)):
    box("T33_LPR_Side_Vent_%02d" % i, (2.61, -1.674, z),
        (0.12, 0.012, 0.009), M["dark"], 0.002)

box("T33_LPR_Flash_Diffuser", (2.608, -1.97, 4.60),
    (0.014, 0.072, 0.09), M["white"], 0.004)
for i, (yy, zz) in enumerate(((-1.985, 4.582), (-1.955, 4.582),
                               (-1.985, 4.618), (-1.955, 4.618))):
    cylinder("T33_LPR_Flash_LED_%02d" % i, (2.596, yy, zz),
             0.008, 0.005, M["led"])

# Weatherproof junction box mounted against the existing pole.
box("T33_LPR_Pole_Junction_Box", (3.115, -1.80, 3.45),
    (0.18, 0.20, 0.28), M["dark"], 0.012)
tube("T33_LPR_Cable_Conduit_Vertical", (3.08, -1.91, 3.59),
     (3.08, -1.91, 4.55), 0.012, M["steel"])
tube("T33_LPR_Cable_Conduit_Horizontal", (3.08, -1.91, 4.55),
     (2.82, -1.91, 4.55), 0.012, M["steel"])
cylinder("T33_LPR_Camera_Cable_Gland", (2.795, -1.91, 4.55),
         0.022, 0.04, M["dark"])

if len(created) != 24 or any(o.type != "MESH" for o in created):
    raise RuntimeError("Expected exactly 24 new mesh objects; got %d" % len(created))

REPORT.parent.mkdir(parents=True, exist_ok=True)
RENDER.parent.mkdir(parents=True, exist_ok=True)
old_camera = scene.camera
old_render = (scene.render.filepath, scene.render.resolution_x, scene.render.resolution_y,
              scene.render.resolution_percentage, scene.render.image_settings.file_format)
old_samples = scene.cycles.samples if scene.render.engine == "CYCLES" else None
cam_data = bpy.data.cameras.new("T33_Temporary_LPR_Camera_Data")
cam = bpy.data.objects.new("T33_Temporary_LPR_Camera", cam_data)
scene.collection.objects.link(cam)
render_ok, render_error = False, None
try:
    target = Vector((2.62, -1.80, 4.61))
    cam.location = Vector((-1.0, -3.2, 4.98))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.15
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
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
model_saved = OUTPUT.is_file() and OUTPUT.stat().st_size > 0
report = {
    "stage": "T33_r1", "input_model": str(INPUT.relative_to(ROOT)),
    "output_model": str(OUTPUT.relative_to(ROOT)),
    "preview": str(RENDER.relative_to(ROOT)), "base_objects": base_objects,
    "added_objects": len(created), "added_mesh_objects": len(created),
    "total_objects": total_objects, "created_names": [o.name for o in created],
    "render_ok": render_ok, "render_error": render_error,
    "model_saved": model_saved,
    "original_LPR_components_preserved": all(bpy.data.objects.get(n) for n in required),
    "validation_passed": (total_objects == base_objects + 24 and render_ok and model_saved)
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("T33 RESULT", json.dumps({k: report[k] for k in
      ("added_objects", "total_objects", "render_ok", "model_saved",
       "validation_passed")}, ensure_ascii=False))
if not report["validation_passed"]:
    raise RuntimeError("T33 validation failed; inspect report and render")
