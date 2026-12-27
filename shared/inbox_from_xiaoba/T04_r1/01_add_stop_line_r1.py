"""T04 r1: add one vehicle stop line before the toll barrier.
All dimensions are provisional and must be checked against surveyed drawings.
"""
from pathlib import Path
import json
import bpy

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found (models/ directory missing)")

MODELS = ROOT / "models"
RENDERS = ROOT / "renders"
LOGS = ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)

INPUT = MODELS / "T03_lane_equipment.blend"
OUTPUT = MODELS / "T04_stop_line.blend"
RENDER = RENDERS / "T04_stop_line_preview.png"
REPORT = LOGS / "T04_stop_line_report.json"

if not INPUT.is_file():
    raise FileNotFoundError("T03 model not found: " + str(INPUT))
if Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError(
        "Blender must open T03 input first. Expected: %s; got: %s"
        % (INPUT, bpy.data.filepath)
    )

scene = bpy.context.scene
base_objects = len(scene.objects)

# T02/T03 geometry: 3.5m lane between islands, barrier at Y=3.2m.
LANE_WIDTH = 3.5
BARRIER_Y = 3.2
STOP_LINE_Y = 2.0
LINE_LENGTH = 3.3
LINE_WIDTH = 0.18
ROAD_SURFACE_Z = 0.0
PAINT_CENTER_Z = 0.006
PAINT_THICKNESS = 0.006

if abs(STOP_LINE_Y) >= abs(BARRIER_Y):
    raise ValueError("Stop line must be upstream of the barrier")
if LINE_LENGTH >= LANE_WIDTH:
    raise ValueError("Stop line must fit inside the lane width")

collection = bpy.data.collections.get("13_T04_Road_Markings")
if collection is None:
    collection = bpy.data.collections.new("13_T04_Road_Markings")
    scene.collection.children.link(collection)

# Use the foundation's existing white road-paint material.
paint = bpy.data.materials.get("Worn_White_Paint")
if paint is None:
    paint = bpy.data.materials.new("T04_Stop_Line_White")
    paint.diffuse_color = (0.82, 0.83, 0.80, 1.0)
    paint.use_nodes = True
    bsdf = paint.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.82, 0.83, 0.80, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.78

hx = LINE_LENGTH / 2.0
hy = LINE_WIDTH / 2.0
hz = PAINT_THICKNESS / 2.0
vertices = [
    (-hx, -hy, -hz), (hx, -hy, -hz),
    (hx, hy, -hz), (-hx, hy, -hz),
    (-hx, -hy, hz), (hx, -hy, hz),
    (hx, hy, hz), (-hx, hy, hz),
]
faces = [
    (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
    (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
]

mesh = bpy.data.meshes.new("T04_Stop_Line_Mesh")
mesh.from_pydata(vertices, [], faces)
mesh.materials.append(paint)
mesh.update()

stop_line = bpy.data.objects.new("T04_Vehicle_Stop_Line", mesh)
collection.objects.link(stop_line)
stop_line.location = (0.0, STOP_LINE_Y, PAINT_CENTER_Z)
stop_line["generated_by"] = "T04_r1"
stop_line["purpose"] = "Vehicle stopping position before toll barrier"
stop_line["dimension_status"] = "Provisional photo-based estimate"

bpy.context.view_layer.update()
actual = tuple(round(v, 4) for v in stop_line.dimensions)
expected = (LINE_LENGTH, LINE_WIDTH, PAINT_THICKNESS)
if any(abs(a - e) > 0.001 for a, e in zip(actual, expected)):
    raise RuntimeError("Stop-line dimension validation failed: %s" % (actual,))
if stop_line.location.z - hz < ROAD_SURFACE_Z:
    raise RuntimeError("Stop line intersects the road surface")

report = {
    "stage": "T04_r1",
    "input_model": "models/T03_lane_equipment.blend",
    "output_model": "models/T04_stop_line.blend",
    "render": "renders/T04_stop_line_preview.png",
    "base_objects": base_objects,
    "added_objects": 1,
    "total_objects": len(scene.objects),
    "stop_line": {
        "object": stop_line.name,
        "center_x_m": 0.0,
        "center_y_m": STOP_LINE_Y,
        "surface_z_m": ROAD_SURFACE_Z,
        "length_m": LINE_LENGTH,
        "width_m": LINE_WIDTH,
        "paint_thickness_m": PAINT_THICKNESS,
        "distance_to_barrier_m": round(BARRIER_Y - STOP_LINE_Y, 3),
        "lane_width_m": LANE_WIDTH,
        "side_clearance_m": round((LANE_WIDTH - LINE_LENGTH) / 2.0, 3),
        "material": paint.name,
    },
    "dimension_status": "provisional, no surveyed dimensions",
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")

scene["stage"] = "T04 r1 vehicle stop line"
scene["T04_dimension_status"] = report["dimension_status"]
scene.render.filepath = str(RENDER)

# Save the native model before rendering so geometry survives a render failure.
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T04 MODEL SAVED", json.dumps(report, ensure_ascii=False), flush=True)
print("T04 RENDER START", flush=True)
bpy.ops.render.render(write_still=True)
print("T04 RENDER SAVED", str(RENDER), flush=True)
print("T04 COMPLETED", flush=True)
