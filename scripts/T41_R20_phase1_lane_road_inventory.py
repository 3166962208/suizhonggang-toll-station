# T41 R20 Phase 1: read-only inventory of lane and road geometry.
# Does not modify or save the source Blend.
import bpy, os, json, hashlib
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_white_terminal_detail_r18.blend")
OUT = os.path.join(ROOT, "reports", "T41_R20_phase1_lane_road_inventory.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def collection_names(obj):
    return sorted(c.name for c in obj.users_collection)

def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return {
        "min": [round(min(p[i] for p in pts), 4) for i in range(3)],
        "max": [round(max(p[i] for p in pts), 4) for i in range(3)],
        "size": [round(max(p[i] for p in pts) - min(p[i] for p in pts), 4) for i in range(3)]
    }

def mesh_materials(obj):
    if obj.type != "MESH":
        return []
    return sorted({m.name for m in obj.data.materials if m})

bpy.ops.wm.open_mainfile(filepath=MODEL)
scene = bpy.context.scene
objects = list(scene.objects)

road_terms = ("road", "asphalt", "pavement", "ground", "lane", "marking", "stripe",
              "arrow", "zebra", "crosswalk", "stopline", "stop_line", "direction",
              "divider", "shoulder", "roadline", "road_line", "traffic_line")
exclude_terms = ("island", "booth", "canopy", "roof", "robot", "terminal", "toll",
                 "guardrail", "barrier", "vehicle", "car", "truck")

candidates = []
for obj in objects:
    names = [obj.name.lower()] + [x.lower() for x in collection_names(obj)]
    hit = sorted({term for term in road_terms if any(term in n for n in names)})
    if not hit:
        continue
    candidates.append({
        "name": obj.name,
        "type": obj.type,
        "collections": collection_names(obj),
        "matched_terms": hit,
        "bbox": bbox_world(obj),
        "vertices": len(obj.data.vertices) if obj.type == "MESH" else None,
        "polygons": len(obj.data.polygons) if obj.type == "MESH" else None,
        "materials": mesh_materials(obj)
    })

low_meshes = []
for obj in objects:
    if obj.type != "MESH":
        continue
    bb = bbox_world(obj)
    if bb["max"][2] <= 1.25 and bb["min"][2] >= -0.35:
        low_meshes.append({
            "name": obj.name,
            "collections": collection_names(obj),
            "bbox": bb,
            "vertices": len(obj.data.vertices),
            "polygons": len(obj.data.polygons),
            "materials": mesh_materials(obj)
        })

collections = []
for col in sorted(bpy.data.collections, key=lambda x: x.name):
    collections.append({
        "name": col.name,
        "direct_objects": len(col.objects),
        "all_objects": len(col.all_objects)
    })

cameras = []
for obj in objects:
    if obj.type == "CAMERA":
        cameras.append({
            "name": obj.name,
            "location": [round(v, 4) for v in obj.location],
            "lens": round(obj.data.lens, 3)
        })

render_root = os.path.join(ROOT, "renders")
overview_files = []
if os.path.isdir(render_root):
    for base, dirs, files in os.walk(render_root):
        dirs[:] = [d for d in dirs if d.lower() not in ("temp", "cache")]
        for name in files:
            lower = name.lower()
            if lower.endswith((".png", ".jpg", ".jpeg", ".webp")) and any(
                term in lower for term in ("station", "overview", "lane", "road", "full")
            ):
                path = os.path.join(base, name)
                try:
                    overview_files.append({
                        "path": path,
                        "bytes": os.path.getsize(path),
                        "modified": os.path.getmtime(path)
                    })
                except OSError:
                    pass

result = {
    "batch": "T41_R20_PHASE1_LANE_ROAD_READ_ONLY_INVENTORY",
    "model": MODEL,
    "model_bytes": os.path.getsize(MODEL),
    "model_sha256": sha256(MODEL),
    "model_modified": False,
    "scene": {
        "objects": len(objects),
        "meshes": sum(1 for o in objects if o.type == "MESH"),
        "curves": sum(1 for o in objects if o.type == "CURVE"),
        "cameras": len(cameras),
        "collections": len(collections)
    },
    "road_lane_candidates": candidates,
    "low_elevation_mesh_count": len(low_meshes),
    "low_elevation_meshes": low_meshes,
    "collections": collections,
    "cameras": cameras,
    "existing_overview_images": sorted(overview_files, key=lambda x: x["modified"], reverse=True)[:40],
    "notes": [
        "Read-only inventory; source Blend was opened but not saved.",
        "Keyword matches are candidates, not proof of correct lane count or visual completeness.",
        "Low-elevation meshes include other low objects; inspect names, collections and bounds before classifying.",
        "This phase is limited to road/lane surfaces and markings; islands, booths, canopy and robot are outside scope."
    ]
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
summary = {
    "report": OUT,
    "model_sha256": result["model_sha256"],
    "scene": result["scene"],
    "road_lane_candidate_count": len(candidates),
    "low_elevation_mesh_count": len(low_meshes),
    "collection_names": [c["name"] for c in collections],
    "overview_images": result["existing_overview_images"][:15],
    "model_modified": False
}
print("R20_PHASE1_INVENTORY_COMPLETE", json.dumps(summary, ensure_ascii=False))
