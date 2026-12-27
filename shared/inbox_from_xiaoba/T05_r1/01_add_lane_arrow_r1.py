"""T05 r1: add one forward-direction arrow to the single toll lane."""
from pathlib import Path
import bpy
import json

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT / "models", ROOT / "renders", ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)

INPUT = MODELS / "T04_stop_line.blend"
OUTPUT = MODELS / "T05_lane_arrow.blend"
RENDER = RENDERS / "T05_lane_arrow_preview.png"
REPORT = LOGS / "T05_lane_arrow_report.json"
if not INPUT.is_file():
    raise FileNotFoundError(str(INPUT))
if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Open T04_stop_line.blend before running this script")
if bpy.context.scene.camera is None:
    raise RuntimeError("Expected review camera is missing from T04 scene")

scene = bpy.context.scene
base_objects = len(scene.objects)

# One forward arrow in the centre of the 3.5m lane.
# +Y is the vehicle travel direction toward the toll canopy.
ARROW_X = 0.0
ARROW_Y = -7.2
ROAD_TOP_Z = 0.0
PAINT_BOTTOM_Z = 0.003
PAINT_THICKNESS = 0.008
POINTS = [
    (-0.12, -2.10), (0.12, -2.10),
    (0.12, -0.25), (0.68, -0.25),
    (0.00, 1.45), (-0.68, -0.25),
    (-0.12, -0.25),
]
if max(abs(x) for x, _ in POINTS) * 2 >= 3.5:
    raise RuntimeError("Arrow exceeds lane width")
if PAINT_BOTTOM_Z <= ROAD_TOP_Z:
    raise RuntimeError("Arrow paint must sit above the road surface")

collection = bpy.data.collections.get("14_T05_Road_Arrow")
if collection is None:
    collection = bpy.data.collections.new("14_T05_Road_Arrow")
    scene.collection.children.link(collection)

paint = bpy.data.materials.get("T05_Arrow_White")
if paint is None:
    paint = bpy.data.materials.new("T05_Arrow_White")
paint.use_nodes = True
paint.diffuse_color = (0.91, 0.92, 0.88, 1.0)
bsdf = paint.node_tree.nodes.get("Principled BSDF")
if bsdf is None:
    raise RuntimeError("Principled BSDF node unavailable")
bsdf.inputs["Base Color"].default_value = (0.91, 0.92, 0.88, 1.0)
bsdf.inputs["Roughness"].default_value = 0.82

n = len(POINTS)
vertices = (
    [(x, y, 0.0) for x, y in POINTS]
    + [(x, y, PAINT_THICKNESS) for x, y in POINTS]
)
faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
for i in range(n):
    j = (i + 1) % n
    faces.append((i, j, j + n, i + n))

mesh = bpy.data.meshes.new("T05_Forward_Arrow_Mesh")
mesh.from_pydata(vertices, [], faces)
mesh.materials.append(paint)
mesh.update()
arrow = bpy.data.objects.new("T05_Lane_Forward_Arrow", mesh)
collection.objects.link(arrow)
arrow.location = (ARROW_X, ARROW_Y, PAINT_BOTTOM_Z)
arrow["generated_by"] = "T05_r1"
arrow["purpose"] = "Single-lane forward direction marking"
arrow["travel_direction"] = "+Y toward toll canopy"
arrow["dimension_status"] = "Provisional photo-based estimate"

bpy.context.view_layer.update()
actual = tuple(round(v, 4) for v in arrow.dimensions)
expected = (1.36, 3.55, PAINT_THICKNESS)
if any(abs(a - e) > 0.002 for a, e in zip(actual, expected)):
    raise RuntimeError("Arrow dimensions mismatch: %s != %s" % (actual, expected))
if arrow.location.z + PAINT_THICKNESS <= ROAD_TOP_Z:
    raise RuntimeError("Arrow is below road surface")

report = {
    "stage": "T05_r1",
    "input_model": "models/T04_stop_line.blend",
    "output_model": "models/T05_lane_arrow.blend",
    "render": "renders/T05_lane_arrow_preview.png",
    "base_objects": base_objects,
    "added_objects": 1,
    "total_objects": len(scene.objects),
    "arrow": {
        "object": arrow.name,
        "center_x_m": ARROW_X,
        "center_y_m": ARROW_Y,
        "travel_direction": "+Y toward toll canopy",
        "width_m": expected[0],
        "length_m": expected[1],
        "paint_thickness_m": PAINT_THICKNESS,
        "road_surface_z_m": ROAD_TOP_Z,
        "material": paint.name,
    },
    "dimension_status": "provisional, no surveyed dimensions",
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
scene["stage"] = "T05 r1 forward lane arrow"
scene["T05_dimension_status"] = report["dimension_status"]
scene.render.filepath = str(RENDER)
scene.render.resolution_x = 900
scene.render.resolution_y = 600
scene.render.resolution_percentage = 100

bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T05 MODEL SAVED", json.dumps(report, ensure_ascii=False), flush=True)
print("T05 RENDER START", flush=True)
bpy.ops.render.render(write_still=True)
print("T05 RENDER SAVED", str(RENDER), flush=True)
print("T05 COMPLETED", flush=True)
