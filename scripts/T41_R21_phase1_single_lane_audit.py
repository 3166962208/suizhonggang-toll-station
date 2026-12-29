# T41 R21 Phase 1: read-only target-lane scene/camera audit.
# Does not alter or save the source Blend.
import bpy, os, json, hashlib, re, math
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_white_terminal_detail_r18.blend")
OUT = os.path.join(ROOT, "reports", "T41_R21_phase1_single_lane_audit.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def world_bbox(obj):
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    if not corners:
        return None
    return {
        "min": [round(min(v[i] for v in corners), 5) for i in range(3)],
        "max": [round(max(v[i] for v in corners), 5) for i in range(3)]
    }

def union_bbox(items):
    boxes = [world_bbox(o) for o in items]
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    return {
        "min": [round(min(b["min"][i] for b in boxes), 5) for i in range(3)],
        "max": [round(max(b["max"][i] for b in boxes), 5) for i in range(3)]
    }

def bbox_center(b):
    if not b:
        return None
    return [(b["min"][i] + b["max"][i]) / 2 for i in range(3)]

def obj_record(o):
    return {
        "name": o.name,
        "type": o.type,
        "location": [round(float(v), 5) for v in o.matrix_world.translation],
        "rotation_euler_deg": [round(math.degrees(float(v)), 3) for v in o.matrix_world.to_euler()],
        "dimensions": [round(float(v), 5) for v in o.dimensions],
        "world_bbox": world_bbox(o),
        "collections": sorted(c.name for c in o.users_collection),
        "hide_render": bool(o.hide_render),
        "hide_viewport": bool(o.hide_viewport),
        "materials": sorted({m.name for m in getattr(o.data, "materials", []) if m})
    }

bpy.ops.wm.open_mainfile(filepath=MODEL)
source_hash = sha256(MODEL)
scene = bpy.context.scene
objects = list(scene.objects)

collection_summary = []
for c in bpy.data.collections:
    direct = len(c.objects)
    if direct:
        collection_summary.append({"name": c.name, "direct_objects": direct})

robot_collection = bpy.data.collections.get("T41_WHITE_TERMINAL")
robot_objects = list(robot_collection.objects) if robot_collection else [
    o for o in objects if "T41_WHITE" in o.name.upper() or "WHITE_TERMINAL" in o.name.upper()
]
robot_bbox = union_bbox(robot_objects)
robot_center = bbox_center(robot_bbox)

lane_groups = []
for lane_num in range(1, 11):
    token = f"{lane_num:02d}"
    pat = re.compile(r"lane[_\-\s]?0?" + str(lane_num) + r"(?:\b|[_\-\s])", re.I)
    members = [o for o in objects if pat.search(o.name)]
    bb = union_bbox(members)
    lane_groups.append({
        "lane": token,
        "object_count": len(members),
        "mean_object_location": [
            round(sum(o.matrix_world.translation[i] for o in members) / len(members), 5)
            for i in range(3)
        ] if members else None,
        "world_bbox": bb,
        "objects": [obj_record(o) for o in sorted(members, key=lambda x: x.name)]
    })

valid_lanes = [x for x in lane_groups if x["object_count"]]
nearest_lane = None
if robot_center and valid_lanes:
    ranked = []
    for lane in valid_lanes:
        c = bbox_center(lane["world_bbox"])
        ranked.append((abs(c[0] - robot_center[0]), lane["lane"], c))
    ranked.sort()
    nearest_lane = {"by_x_distance_only": ranked[0][1], "x_distance_m": round(ranked[0][0], 5),
                    "lane_bbox_center": [round(v, 5) for v in ranked[0][2]],
                    "note": "Candidate only; final lane/island relation requires spatial and visual confirmation."}

island_matches = [o for o in objects if re.search(r"island[_\-\s]?(04|05)(?:\b|[_\-\s])", o.name, re.I)]
vehicle_matches = [o for o in objects if any(k in o.name.lower() for k in ("vehicle", "car_", "truck", "sedan", "bus"))]
booth_matches = [o for o in objects if any(k in o.name.lower() for k in ("booth", "toll_booth", "tollbooth", "收费亭"))]
road_matches = [o for o in objects if o.name.lower().startswith("road__")]

cameras = []
for o in objects:
    if o.type == "CAMERA":
        direction = o.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        cameras.append({
            "name": o.name,
            "location": [round(float(v), 5) for v in o.matrix_world.translation],
            "rotation_euler_deg": [round(math.degrees(float(v)), 3) for v in o.matrix_world.to_euler()],
            "view_direction": [round(float(v), 5) for v in direction],
            "lens_mm": round(float(o.data.lens), 3),
            "sensor_width_mm": round(float(o.data.sensor_width), 3),
            "clip_start": round(float(o.data.clip_start), 4),
            "clip_end": round(float(o.data.clip_end), 2),
            "is_active": scene.camera == o
        })

render_settings = {
    "engine": scene.render.engine,
    "resolution": [scene.render.resolution_x, scene.render.resolution_y],
    "resolution_percentage": scene.render.resolution_percentage,
    "cycles_samples": getattr(scene.cycles, "samples", None),
    "cycles_preview_samples": getattr(scene.cycles, "preview_samples", None),
    "cycles_device": getattr(scene.cycles, "device", None),
    "cycles_denoising": getattr(scene.cycles, "use_denoising", None),
    "view_transform": scene.view_settings.view_transform,
    "look": scene.view_settings.look,
    "exposure": scene.view_settings.exposure,
    "gamma": scene.view_settings.gamma,
    "world": scene.world.name if scene.world else None,
    "active_camera": scene.camera.name if scene.camera else None
}

result = {
    "batch": "T41_R21_PHASE1_SINGLE_LANE_READ_ONLY_AUDIT",
    "source_model": MODEL,
    "source_model_sha256": source_hash,
    "source_model_modified": False,
    "scene": {
        "objects": len(objects),
        "meshes": sum(1 for o in objects if o.type == "MESH"),
        "curves": sum(1 for o in objects if o.type == "CURVE"),
        "cameras": len(cameras),
        "collections": collection_summary
    },
    "target_lane_context": {
        "user_defined_location": "between island_04 and island_05",
        "robot_position_requirement": "left side of lane",
        "robot_orientation_requirement": "front faces lane; interaction panel faces driver window",
        "lane_groups": lane_groups,
        "nearest_lane_by_robot_x_only": nearest_lane,
        "island_04_05_named_objects": [obj_record(o) for o in island_matches]
    },
    "robot": {
        "collection_found": bool(robot_collection),
        "object_count": len(robot_objects),
        "world_bbox": robot_bbox,
        "world_bbox_center": [round(v, 5) for v in robot_center] if robot_center else None,
        "objects": [obj_record(o) for o in sorted(robot_objects, key=lambda x: x.name)]
    },
    "nearby_context": {
        "road_object_count": len(road_matches),
        "road_objects": [obj_record(o) for o in road_matches],
        "vehicle_name_matches": [obj_record(o) for o in vehicle_matches],
        "booth_name_matches": [obj_record(o) for o in booth_matches]
    },
    "cameras": cameras,
    "render_settings": render_settings,
    "notes": [
        "This is a read-only inventory. No object transforms, materials, visibility or render settings were changed.",
        "Lane ID candidate based on robot X proximity is not treated as a confirmed mapping without checking the island/driver interaction geometry.",
        "Physical 1:1 dimensions remain unaccepted unless supported by manufacturer drawings or site measurements."
    ]
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
summary = {
    "source_sha256": source_hash,
    "scene": result["scene"],
    "robot_object_count": len(robot_objects),
    "robot_bbox": robot_bbox,
    "nearest_lane_candidate": nearest_lane,
    "lane_groups": [{"lane": x["lane"], "objects": x["object_count"], "bbox": x["world_bbox"]} for x in lane_groups],
    "island_named_matches": [o.name for o in island_matches],
    "vehicle_name_matches": [o.name for o in vehicle_matches],
    "booth_name_matches": [o.name for o in booth_matches],
    "cameras": cameras,
    "render_settings": render_settings,
    "report": OUT,
    "source_model_modified": False
}
print("R21_PHASE1_AUDIT_COMPLETE", json.dumps(summary, ensure_ascii=False))
