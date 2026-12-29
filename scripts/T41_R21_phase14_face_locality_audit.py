# T41 R21 Phase 14: face-level world-space locality audit for road slabs/canopy.
# Read-only. Also records modifiers on vehicle_01 and island_04/island_05 objects.
import bpy, os, json, hashlib
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_lane05_prototype_r21b.blend")
OUT = os.path.join(ROOT, "reports", "T41_R21_phase14_face_locality_audit.json")
LANE = {"min_x": -4.3, "max_x": -0.75, "min_y": -42.0, "max_y": 1.245}
EPS = 0.01

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def modifier_info(obj):
    out = []
    for m in obj.modifiers:
        item = {"name":m.name,"type":m.type,"show_viewport":m.show_viewport,"show_render":m.show_render}
        for key in ("width","segments","limit_method","angle_limit","levels","render_levels","quality","thickness","offset","strength"):
            if hasattr(m,key):
                v=getattr(m,key)
                try:
                    item[key]=round(float(v),5)
                except Exception:
                    item[key]=str(v)
        out.append(item)
    return out

def face_record(obj, poly):
    pts = [obj.matrix_world @ obj.data.vertices[i].co for i in poly.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    cen = [sum(p[i] for p in pts)/len(pts) for i in range(3)]
    return {
        "polygon": poly.index,
        "vertices": len(poly.vertices),
        "centroid": [round(v,4) for v in cen],
        "bbox_min": [round(v,4) for v in lo],
        "bbox_max": [round(v,4) for v in hi],
        "fully_inside_lane": (
            lo[0] >= LANE["min_x"]-EPS and hi[0] <= LANE["max_x"]+EPS and
            lo[1] >= LANE["min_y"]-EPS and hi[1] <= LANE["max_y"]+EPS
        ),
        "intersects_lane": not (
            hi[0] < LANE["min_x"]-EPS or lo[0] > LANE["max_x"]+EPS or
            hi[1] < LANE["min_y"]-EPS or lo[1] > LANE["max_y"]+EPS
        )
    }

bpy.ops.wm.open_mainfile(filepath=MODEL)
model_hash = sha256(MODEL)
scene = bpy.context.scene

surface_groups = {
    "road_slabs": [o for o in scene.objects if o.name.lower().startswith("road__slab__")],
    "canopy": [o for o in scene.objects if o.name.lower().startswith("canopy__")]
}
face_audits = {}
for group_name, objects in surface_groups.items():
    object_summaries = []
    all_local_faces = []
    for obj in objects:
        if obj.type != "MESH":
            continue
        faces = [face_record(obj,p) for p in obj.data.polygons]
        contained = [f for f in faces if f["fully_inside_lane"]]
        intersecting = [f for f in faces if f["intersects_lane"]]
        object_summaries.append({
            "name": obj.name,
            "vertex_count": len(obj.data.vertices),
            "polygon_count": len(obj.data.polygons),
            "mesh_data_users": obj.data.users,
            "material_names": [m.name if m else None for m in obj.data.materials],
            "fully_inside_lane_face_count": len(contained),
            "intersecting_lane_face_count": len(intersecting),
            "noncontained_intersecting_face_count": len([f for f in intersecting if not f["fully_inside_lane"]]),
            "fully_inside_lane_faces": contained,
            "intersecting_face_examples": [f for f in intersecting if not f["fully_inside_lane"]][:10]
        })
        for f in contained:
            all_local_faces.append({"object":obj.name,**f})
    face_audits[group_name] = {
        "object_count": len(objects),
        "total_polygons": sum(x["polygon_count"] for x in object_summaries),
        "fully_inside_lane_face_count": len(all_local_faces),
        "objects": object_summaries,
        "local_face_candidates": all_local_faces
    }

modifier_groups = {
    "vehicle_01": [o for o in scene.objects if o.name.lower().startswith("vehicle_01__")],
    "island_04_05": [o for o in scene.objects if o.name.lower().startswith(("island_04__","island_05__"))]
}
modifiers = {}
for group_name, objects in modifier_groups.items():
    modifiers[group_name] = [
        {
            "name":o.name,
            "type":o.type,
            "mesh_data_users":o.data.users if o.type=="MESH" else None,
            "modifiers":modifier_info(o)
        } for o in objects
    ]

result = {
    "batch":"T41_R21_PHASE14_FACE_LOCALITY_AUDIT",
    "model":MODEL,
    "model_sha256":model_hash,
    "model_modified":False,
    "lane_corridor":LANE,
    "face_audits":face_audits,
    "modifier_inventory":modifiers,
    "notes":[
        "Only polygons fully contained within the lane corridor are marked as safe lane-local material candidates.",
        "Intersecting polygons that cross lane boundaries must not be assigned a lane-only material.",
        "Object-level edits to global road surface/canopy meshes are not safe for lane-only approval.",
        "Vehicle and booth mesh-data users are recorded before any future geometry edit."
    ]
}
os.makedirs(os.path.dirname(OUT),exist_ok=True)
with open(OUT,"w",encoding="utf-8") as f:
    json.dump(result,f,ensure_ascii=False,indent=2)
summary={
    "model_sha256":model_hash,
    "lane_corridor":LANE,
    "road_slabs":{"objects":face_audits["road_slabs"]["object_count"],"polygons":face_audits["road_slabs"]["total_polygons"],"local_face_candidates":face_audits["road_slabs"]["fully_inside_lane_face_count"],"object_summaries":[{"name":x["name"],"polygons":x["polygon_count"],"fully_inside":x["fully_inside_lane_face_count"],"intersecting":x["intersecting_lane_face_count"]} for x in face_audits["road_slabs"]["objects"]]},
    "canopy":{"objects":face_audits["canopy"]["object_count"],"polygons":face_audits["canopy"]["total_polygons"],"local_face_candidates":face_audits["canopy"]["fully_inside_lane_face_count"],"object_summaries":[{"name":x["name"],"polygons":x["polygon_count"],"fully_inside":x["fully_inside_lane_face_count"],"intersecting":x["intersecting_lane_face_count"]} for x in face_audits["canopy"]["objects"]]},
    "modifiers":modifiers,
    "report":OUT
}
print("R21_PHASE14_FACE_LOCALITY_COMPLETE",json.dumps(summary,ensure_ascii=False))
