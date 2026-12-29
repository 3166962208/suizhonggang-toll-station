# T41 R21 Phase 13: read-only spatial inventory of lane_05-local candidates.
# Opens R21b and writes JSON only; no geometry/material/settings are changed.
import bpy, os, json, hashlib
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_lane05_prototype_r21b.blend")
OUT = os.path.join(ROOT, "reports", "T41_R21_phase13_local_spatial_inventory.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def bbox_world(obj):
    if obj.type not in {"MESH", "CURVE", "FONT", "SURFACE", "META"}:
        return None
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    if not pts:
        return None
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    return {
        "min": [round(v, 4) for v in lo],
        "max": [round(v, 4) for v in hi],
        "size": [round(hi[i]-lo[i], 4) for i in range(3)]
    }

def mat_slots(obj):
    return [
        {
            "name": slot.material.name if slot.material else None,
            "link": slot.link,
            "users": slot.material.users if slot.material else None
        } for slot in obj.material_slots
    ]

bpy.ops.wm.open_mainfile(filepath=MODEL)
source_hash = sha256(MODEL)
scene = bpy.context.scene

groups = {
    "lane_05": [],
    "vehicle_01": [],
    "island_04_05": [],
    "road_surfaces": [],
    "road_slabs": [],
    "road_other": [],
    "canopy": []
}

for obj in scene.objects:
    n = obj.name.lower()
    item = {
        "name": obj.name,
        "type": obj.type,
        "world_bbox": bbox_world(obj),
        "mesh_vertices": len(obj.data.vertices) if obj.type == "MESH" else None,
        "mesh_polygons": len(obj.data.polygons) if obj.type == "MESH" else None,
        "mesh_data_users": obj.data.users if obj.type == "MESH" else None,
        "materials": mat_slots(obj),
        "collections": sorted(c.name for c in obj.users_collection)
    }
    if n.startswith("lane_05__"):
        groups["lane_05"].append(item)
    elif n.startswith("vehicle_01__"):
        groups["vehicle_01"].append(item)
    elif n.startswith(("island_04__", "island_05__")):
        groups["island_04_05"].append(item)
    elif n.startswith("road__road_surface__"):
        groups["road_surfaces"].append(item)
    elif n.startswith("road__slab__"):
        groups["road_slabs"].append(item)
    elif n.startswith("road__"):
        groups["road_other"].append(item)
    elif n.startswith("canopy__"):
        groups["canopy"].append(item)

# Derive target-lane corridor from actual lane_05 markings and island bounds.
lane_items = groups["lane_05"]
lane_bounds = [x["world_bbox"] for x in lane_items if x["world_bbox"]]
if lane_bounds:
    lane_region = {
        "min_x": round(min(b["min"][0] for b in lane_bounds), 4),
        "max_x": round(max(b["max"][0] for b in lane_bounds), 4),
        "min_y": round(min(b["min"][1] for b in lane_bounds), 4),
        "max_y": round(max(b["max"][1] for b in lane_bounds), 4)
    }
else:
    lane_region = None

# A slab is lane-local only if its footprint is contained in a single-lane-width
# corridor; mere bounding-box intersection is not enough.
local_slab_candidates = []
for x in groups["road_slabs"]:
    b = x["world_bbox"]
    if not b or not lane_region:
        continue
    overlap_x = not (b["max"][0] < lane_region["min_x"] or b["min"][0] > lane_region["max_x"])
    overlap_y = not (b["max"][1] < lane_region["min_y"] or b["min"][1] > lane_region["max_y"])
    if overlap_x and overlap_y:
        local_slab_candidates.append({
            "name": x["name"],
            "world_bbox": b,
            "contained_in_lane_width": b["min"][0] >= lane_region["min_x"]-0.05 and b["max"][0] <= lane_region["max_x"]+0.05,
            "material_names": [m["name"] for m in x["materials"]]
        })

# Canopy members are classed by actual footprint; any broad member is shared.
canopy_classification = []
for x in groups["canopy"]:
    b = x["world_bbox"]
    if not b:
        continue
    local = (b["size"][0] <= 8.0 and b["size"][1] <= 18.0 and
             b["max"][0] >= -8.0 and b["min"][0] <= 1.5 and
             b["max"][1] >= -18.0 and b["min"][1] <= 4.0)
    canopy_classification.append({
        "name": x["name"],
        "world_bbox": b,
        "candidate_lane_local": local,
        "material_names": [m["name"] for m in x["materials"]]
    })

vehicle_geometry = [
    {
        "name": x["name"],
        "world_bbox": x["world_bbox"],
        "vertices": x["mesh_vertices"],
        "polygons": x["mesh_polygons"],
        "mesh_data_users": x["mesh_data_users"],
        "materials": [m["name"] for m in x["materials"]]
    } for x in groups["vehicle_01"]
]

result = {
    "batch": "T41_R21_PHASE13_LOCAL_SPATIAL_INVENTORY",
    "model": MODEL,
    "model_sha256": source_hash,
    "model_modified": False,
    "scene_object_count": len(scene.objects),
    "lane_05_world_bounds": lane_region,
    "counts": {k: len(v) for k, v in groups.items()},
    "groups": groups,
    "road_slab_candidates_intersecting_lane05": local_slab_candidates,
    "canopy_spatial_classification": canopy_classification,
    "vehicle_01_geometry_summary": vehicle_geometry,
    "rules": [
        "Do not modify shared road surface meshes in a lane-only prototype.",
        "Only assign local surface materials to individually bounded slab objects that are actually confined to lane_05.",
        "Do not modify broad canopy members that span multiple lanes; classify them as shared unless their world bounds prove otherwise.",
        "Vehicle_01 and island_04/island_05 objects are target-local by object naming, but inspect shared mesh-data users before geometry edits."
    ]
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
summary = {
    "model_sha256": source_hash,
    "scene_object_count": len(scene.objects),
    "lane_05_world_bounds": lane_region,
    "counts": result["counts"],
    "road_slab_candidates_intersecting_lane05": local_slab_candidates,
    "canopy_spatial_classification": canopy_classification,
    "vehicle_01_geometry_summary": vehicle_geometry,
    "report": OUT
}
print("R21_PHASE13_SPATIAL_INVENTORY_COMPLETE", json.dumps(summary, ensure_ascii=False))
