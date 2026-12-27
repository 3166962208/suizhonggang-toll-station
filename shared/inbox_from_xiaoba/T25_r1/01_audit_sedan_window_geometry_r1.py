"""T25 r1: audit actual sedan glass geometry; read-only, no model changes."""
from pathlib import Path
import bpy, json, math
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")

INPUT = ROOT / "models" / "T24_silver_sedan_window_trim.blend"
OUTPUT = ROOT / "logs" / "T25_window_geometry_audit.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T24_silver_sedan_window_trim.blend")

def bounds(obj):
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return {
        "min": [round(min(p[i] for p in pts), 4) for i in range(3)],
        "max": [round(max(p[i] for p in pts), 4) for i in range(3)],
        "dimensions": [round(max(p[i] for p in pts) - min(p[i] for p in pts), 4) for i in range(3)]
    }

def descendant(obj, root):
    cur = obj.parent
    while cur:
        if cur == root:
            return True
        cur = cur.parent
    return obj == root

def describe(obj, samples=False):
    item = {
        "name": obj.name,
        "type": obj.type,
        "parent": obj.parent.name if obj.parent else None,
        "collections": sorted(c.name for c in obj.users_collection),
        "materials": [m.name for m in obj.data.materials] if obj.type == "MESH" else [],
        "vertex_count": len(obj.data.vertices) if obj.type == "MESH" else 0,
        "bounds_world": bounds(obj)
    }
    if samples and obj.type == "MESH":
        verts = list(obj.data.vertices)
        step = max(1, math.ceil(len(verts) / 24))
        pts = [obj.matrix_world @ verts[i].co for i in range(0, len(verts), step)][:24]
        item["sample_world_vertices"] = [[round(v.x, 4), round(v.y, 4), round(v.z, 4)] for v in pts]
    return item

root = bpy.data.objects.get("T17_Silver_Sedan_Root")
if root:
    vehicle = [o for o in bpy.context.scene.objects if descendant(o, root)]
else:
    vehicle = [o for o in bpy.context.scene.objects if o.name.startswith(("T17_", "T23_", "T24_"))]

tokens = ("glass", "window", "windshield", "windscreen", "screen", "窗", "挡风", "挡玻璃")
window_candidates = []
vehicle_meshes = []
for obj in vehicle:
    if obj.type != "MESH":
        continue
    vehicle_meshes.append(describe(obj))
    mats = " ".join(m.name.lower() for m in obj.data.materials if m)
    if any(t in obj.name.lower() or t in mats for t in tokens):
        window_candidates.append(describe(obj, samples=True))

t24_trims = [
    describe(obj, samples=True)
    for obj in bpy.context.scene.objects
    if obj.get("generated_by") == "T24_r1" or obj.name.startswith("T24_")
]

result = {
    "stage": "T25_r1",
    "mode": "read_only_geometry_audit",
    "input_model": str(INPUT.relative_to(ROOT)),
    "scene_object_count": len(bpy.context.scene.objects),
    "vehicle_root_found": root is not None,
    "vehicle_mesh_count": len(vehicle_meshes),
    "vehicle_meshes": vehicle_meshes,
    "window_candidates": window_candidates,
    "t24_trim_objects": t24_trims,
    "camera": bpy.context.scene.camera.name if bpy.context.scene.camera else None,
    "notes": [
        "No geometry or materials were modified.",
        "World-space bounds and sampled vertices are provided for precise T26 trim placement."
    ]
}
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("T25 AUDIT COMPLETED")
print("vehicle_mesh_count:", len(vehicle_meshes))
print("window_candidate_count:", len(window_candidates))
print("t24_trim_count:", len(t24_trims))
print("audit_json:", OUTPUT)
