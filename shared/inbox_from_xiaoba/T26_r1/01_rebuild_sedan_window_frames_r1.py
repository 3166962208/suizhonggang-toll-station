"""T26 r1: rebuild sedan window frames from audited glass mesh geometry."""
from pathlib import Path
import bpy, json
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")

INPUT = ROOT / "models" / "T24_silver_sedan_window_trim.blend"
OUTPUT_MODEL = ROOT / "models" / "T26_silver_sedan_window_frames.blend"
OUTPUT_RENDER = ROOT / "renders" / "T26_silver_sedan_window_frames_preview.png"
OUTPUT_REPORT = ROOT / "logs" / "T26_silver_sedan_window_frames_report.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T24_silver_sedan_window_trim.blend")
if bpy.context.scene.camera is None:
    raise RuntimeError("Review camera is missing")

OLD_NAMES = [
    "T24_FrontWindow_Upper_-1", "T24_FrontWindow_Lower_-1", "T24_FrontWindow_A_-1",
    "T24_RearWindow_Upper_-1", "T24_RearWindow_Lower_-1", "T24_RearWindow_C_-1",
    "T24_FrontWindow_Upper_1", "T24_FrontWindow_Lower_1", "T24_FrontWindow_A_1",
    "T24_RearWindow_Upper_1", "T24_RearWindow_Lower_1", "T24_RearWindow_C_1",
    "T24_Windshield_Lower_Seal", "T24_RearGlass_Lower_Seal"
]
WINDOWS = [
    "T17_Front_Windshield", "T17_Rear_Windshield",
    "T17_Front_Side_Window_-1", "T17_Rear_Side_Window_-1",
    "T17_Front_Side_Window_1", "T17_Rear_Side_Window_1"
]
for name in OLD_NAMES:
    if bpy.data.objects.get(name) is None:
        raise RuntimeError("Missing expected T24 object: " + name)
for name in WINDOWS:
    obj = bpy.data.objects.get(name)
    if obj is None or obj.type != "MESH" or not obj.data.polygons:
        raise RuntimeError("Missing glass mesh: " + name)
    if max(len(p.vertices) for p in obj.data.polygons) != 4:
        raise RuntimeError("Expected quad glass mesh: " + name)

base_count = len(bpy.context.scene.objects)
for name in OLD_NAMES:
    bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
old_collection = bpy.data.collections.get("37_T24_Window_Trim")
if old_collection and not old_collection.objects:
    bpy.data.collections.remove(old_collection)

collection = bpy.data.collections.new("38_T26_Window_Frames")
bpy.context.scene.collection.children.link(collection)

def material(name, color, metallic, roughness):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

rubber = material("T26_Window_Rubber", (0.018, 0.024, 0.030), 0.05, 0.62)
chrome = material("T26_Satin_Chrome", (0.48, 0.53, 0.58), 0.78, 0.27)

def outward_axis(name):
    if name == "T17_Front_Windshield":
        return Vector((0, 1, 0))
    if name == "T17_Rear_Windshield":
        return Vector((0, -1, 0))
    return Vector((-1 if name.endswith("_-1") else 1, 0, 0))

def make_outline(name, points, mat, radius, offset):
    curve = bpy.data.curves.new(name + "_Curve", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    curve.use_fill_caps = True
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for index, point in enumerate(points):
        p = point + offset
        spline.points[index].co = (p.x, p.y, p.z, 1.0)
    spline.use_cyclic_u = True
    obj = bpy.data.objects.new(name, curve)
    collection.objects.link(obj)
    curve.materials.append(mat)
    obj["generated_by"] = "T26_r1"
    obj["source_geometry"] = "audited glass quad"
    return obj

created = []
source_geometry = {}
for name in WINDOWS:
    glass = bpy.data.objects[name]
    polygon = max(glass.data.polygons, key=lambda p: p.area)
    points = [glass.matrix_world @ glass.data.vertices[i].co for i in polygon.vertices]
    normal_matrix = glass.matrix_world.to_3x3().inverted().transposed()
    normal = (normal_matrix @ polygon.normal).normalized()
    axis = outward_axis(name)
    if normal.dot(axis) < 0:
        normal.negate()
    source_geometry[name] = [[round(v.x, 5), round(v.y, 5), round(v.z, 5)] for v in points]
    rubber_obj = make_outline("T26_" + name.replace("T17_", "") + "_Rubber_Seal",
                               points, rubber, 0.010, normal * 0.006)
    chrome_obj = make_outline("T26_" + name.replace("T17_", "") + "_Chrome_Trim",
                              points, chrome, 0.0035, normal * 0.016)
    created.extend([rubber_obj.name, chrome_obj.name])

if len(created) != 12 or any(bpy.data.objects.get(n) is None for n in created):
    raise RuntimeError("T26 frame creation validation failed")
if any(bpy.data.objects.get(n) is not None for n in OLD_NAMES):
    raise RuntimeError("T24 misplaced trim cleanup failed")

scene = bpy.context.scene
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(OUTPUT_RENDER)
OUTPUT_RENDER.parent.mkdir(parents=True, exist_ok=True)
OUTPUT_MODEL.parent.mkdir(parents=True, exist_ok=True)
OUTPUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT_MODEL))

report = {
    "stage": "T26_r1",
    "input_model": str(INPUT.relative_to(ROOT)),
    "output_model": str(OUTPUT_MODEL.relative_to(ROOT)),
    "render": str(OUTPUT_RENDER.relative_to(ROOT)),
    "base_objects": base_count,
    "removed_count": len(OLD_NAMES),
    "removed_objects": OLD_NAMES,
    "added_count": len(created),
    "added_objects": created,
    "total_objects": len(bpy.context.scene.objects),
    "window_source_vertices_world": source_geometry,
    "rubber_offset": 0.006,
    "chrome_offset": 0.016,
    "validation_passed": len(created) == 12 and len(bpy.context.scene.objects) == base_count - 2
}
if not report["validation_passed"]:
    raise RuntimeError("T26 final object-count validation failed")
OUTPUT_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("T26 COMPLETED", json.dumps(report, ensure_ascii=False))
