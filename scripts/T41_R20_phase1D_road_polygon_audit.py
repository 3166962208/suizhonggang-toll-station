# T41 R20 Phase 1D: read-only polygon footprint and coplanar overlap audit.
# Opens the source Blend, extracts world-space geometry and never saves it.
import bpy, os, json, hashlib, math
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_white_terminal_detail_r18.blend")
OUT = os.path.join(ROOT, "reports", "T41_R20_phase1D_road_polygon_audit.json")
EPS = 1e-8
OVERLAP_MIN = 1e-4

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def cross2(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])

def signed_area(poly):
    return 0.5 * sum(poly[i][0]*poly[(i+1)%len(poly)][1] -
                     poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))

def point_in_triangle(p, a, b, c, orient):
    e1 = orient * cross2(a, b, p)
    e2 = orient * cross2(b, c, p)
    e3 = orient * cross2(c, a, p)
    return e1 >= -EPS and e2 >= -EPS and e3 >= -EPS

def triangulate(poly):
    if len(poly) < 3:
        return []
    if len(poly) == 3:
        return [poly]
    orient = 1.0 if signed_area(poly) >= 0 else -1.0
    ids = list(range(len(poly)))
    triangles = []
    guard = 0
    while len(ids) > 3 and guard < len(poly) * len(poly):
        guard += 1
        ear_found = False
        for j in range(len(ids)):
            ia, ib, ic = ids[j-1], ids[j], ids[(j+1) % len(ids)]
            a, b, c = poly[ia], poly[ib], poly[ic]
            if orient * cross2(a, b, c) <= EPS:
                continue
            if any(point_in_triangle(poly[k], a, b, c, orient)
                   for k in ids if k not in (ia, ib, ic)):
                continue
            triangles.append([a, b, c])
            ids.pop(j)
            ear_found = True
            break
        if not ear_found:
            return None
    if len(ids) == 3:
        triangles.append([poly[ids[0]], poly[ids[1]], poly[ids[2]]])
    return triangles

def line_intersection(p, q, a, b):
    r = (q[0]-p[0], q[1]-p[1])
    s = (b[0]-a[0], b[1]-a[1])
    den = r[0]*s[1] - r[1]*s[0]
    if abs(den) < EPS:
        return q
    ap = (a[0]-p[0], a[1]-p[1])
    t = (ap[0]*s[1] - ap[1]*s[0]) / den
    return (p[0] + t*r[0], p[1] + t*r[1])

def clip_convex(subject, clip):
    output = list(subject)
    orient = 1.0 if signed_area(clip) >= 0 else -1.0
    for i in range(len(clip)):
        a, b = clip[i], clip[(i+1) % len(clip)]
        inp = output
        output = []
        if not inp:
            break
        s = inp[-1]
        s_in = orient * cross2(a, b, s) >= -EPS
        for e in inp:
            e_in = orient * cross2(a, b, e) >= -EPS
            if e_in:
                if not s_in:
                    output.append(line_intersection(s, e, a, b))
                output.append(e)
            elif s_in:
                output.append(line_intersection(s, e, a, b))
            s, s_in = e, e_in
    return output

def poly_bbox(poly):
    return (min(p[0] for p in poly), min(p[1] for p in poly),
            max(p[0] for p in poly), max(p[1] for p in poly))

def bbox_overlap(a, b):
    return not (a[2] <= b[0] + EPS or b[2] <= a[0] + EPS or
                a[3] <= b[1] + EPS or b[3] <= a[1] + EPS)

def polygon_area(poly):
    return abs(signed_area(poly)) if len(poly) >= 3 else 0.0

def material_names(obj):
    return sorted({m.name for m in obj.data.materials if m})

bpy.ops.wm.open_mainfile(filepath=MODEL)
source_hash = sha256(MODEL)
scene = bpy.context.scene

targets = []
for obj in scene.objects:
    n = obj.name.lower()
    if obj.type == "MESH" and (
        n.startswith("road__road_surface__") or
        n.startswith("road__slab__") or
        n == "road__joint__20" or
        n == "road__centerline__46" or
        n == "road__edge_line__18"
    ):
        world = [obj.matrix_world @ v.co for v in obj.data.vertices]
        zvals = [v.z for v in world]
        bb = {
            "min": [round(min(v[i] for v in world), 5) for i in range(3)],
            "max": [round(max(v[i] for v in world), 5) for i in range(3)]
        }
        face_records = []
        triangles = []
        failed_faces = []
        for pi, face in enumerate(obj.data.polygons):
            pts3 = [world[idx] for idx in face.vertices]
            pts2 = [(float(v.x), float(v.y)) for v in pts3]
            tris = triangulate(pts2)
            if tris is None:
                failed_faces.append(pi)
                continue
            for tri in tris:
                triangles.append({
                    "xy": tri,
                    "bbox": poly_bbox(tri),
                    "z": sum(v.z for v in pts3) / len(pts3)
                })
            face_records.append({
                "polygon": pi,
                "vertex_count": len(face.vertices),
                "z_min": round(min(v.z for v in pts3), 6),
                "z_max": round(max(v.z for v in pts3), 6),
                "xy_area_m2": round(polygon_area(pts2), 6),
                "xy_vertices": [[round(x, 5), round(y, 5)] for x, y in pts2]
            })
        targets.append({
            "name": obj.name,
            "vertices": len(obj.data.vertices),
            "polygons": len(obj.data.polygons),
            "materials": material_names(obj),
            "world_bbox": bb,
            "z_min": round(min(zvals), 6),
            "z_max": round(max(zvals), 6),
            "mean_z": round(sum(zvals)/len(zvals), 6),
            "face_area_sum_m2": round(sum(x["xy_area_m2"] for x in face_records), 6),
            "triangles_for_overlap": triangles,
            "triangulation_failed_faces": failed_faces,
            "faces": face_records
        })

# Test actual projected polygon overlap only for objects whose planes are coplanar.
overlaps = []
for i in range(len(targets)):
    a = targets[i]
    ta = a["triangles_for_overlap"]
    for j in range(i+1, len(targets)):
        b = targets[j]
        if abs(a["mean_z"] - b["mean_z"]) > 1e-5:
            continue
        tb = b["triangles_for_overlap"]
        area_sum = 0.0
        pair_count = 0
        for xa in ta:
            for xb in tb:
                if abs(xa["z"] - xb["z"]) > 1e-5 or not bbox_overlap(xa["bbox"], xb["bbox"]):
                    continue
                inter = clip_convex(xa["xy"], xb["xy"])
                area = polygon_area(inter)
                if area > OVERLAP_MIN:
                    area_sum += area
                    pair_count += 1
        if area_sum > OVERLAP_MIN:
            overlaps.append({
                "object_a": a["name"],
                "object_b": b["name"],
                "coplanar_z_m": round((a["mean_z"] + b["mean_z"]) / 2.0, 6),
                "intersection_area_m2": round(area_sum, 6),
                "intersecting_triangle_pairs": pair_count
            })

summary_targets = []
for item in targets:
    summary_targets.append({
        "name": item["name"],
        "vertices": item["vertices"],
        "polygons": item["polygons"],
        "materials": item["materials"],
        "world_bbox": item["world_bbox"],
        "z_min": item["z_min"],
        "z_max": item["z_max"],
        "mean_z": item["mean_z"],
        "face_area_sum_m2": item["face_area_sum_m2"],
        "triangulation_failed_faces": item["triangulation_failed_faces"]
    })

result = {
    "batch": "T41_R20_PHASE1D_ROAD_POLYGON_AUDIT",
    "source_model": MODEL,
    "source_model_sha256": source_hash,
    "source_model_modified": False,
    "audited_object_count": len(targets),
    "objects": summary_targets,
    "coplanar_polygon_overlaps": overlaps,
    "overlap_algorithm": "World-space XY polygons triangulated by ear clipping and intersected by convex polygon clipping; only coplanar pairs tested.",
    "threshold_m2": OVERLAP_MIN,
    "notes": [
        "Different Z layers are not classified as coplanar overlap.",
        "Bounding-box overlap alone is not treated as polygon overlap.",
        "Any triangulation failures are listed per object and make related overlap conclusions incomplete."
    ]
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("R20_PHASE1D_POLYGON_AUDIT_COMPLETE", json.dumps({
    "source_model_sha256": source_hash,
    "audited_object_count": len(targets),
    "overlap_count": len(overlaps),
    "overlaps": overlaps,
    "triangulation_failures": {x["name"]: x["triangulation_failed_faces"] for x in targets if x["triangulation_failed_faces"]},
    "report": OUT,
    "source_model_modified": False
}, ensure_ascii=False))
