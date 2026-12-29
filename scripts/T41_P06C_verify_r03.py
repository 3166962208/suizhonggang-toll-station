# Independent read-only verification of the saved P06-C R03 model.
import bpy, json, hashlib
from pathlib import Path

ROOT = Path("D:/software/blender/projects")
MODEL = ROOT / "models/T41_white_terminal_standalone_r03_p06c_photo10_grille_fix.blend"
BASELINE = ROOT / "models/T41_white_terminal_standalone_r02_reflector_fix.blend"
EXPECTED_MODEL_SHA = "d8775cba9fe88f555989960bb7a725064332d8ff64b16ce9c7e121c4fe2e1c84"
EXPECTED_BASELINE_SHA = "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c"
CHEVRONS = ("T41_R3_front_chevrons_upper", "T41_R3_front_chevrons_lower")
REMOVED = ("T41_R16_front_speaker_grille_upper", "T41_R16_front_speaker_grille_lower")

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def components(mesh):
    adjacency = [[] for _ in mesh.vertices]
    for edge in mesh.edges:
        a, b = edge.vertices
        adjacency[a].append(b)
        adjacency[b].append(a)
    unseen = set(range(len(mesh.vertices)))
    result = []
    while unseen:
        root = unseen.pop()
        stack = [root]
        ids = [root]
        while stack:
            current = stack.pop()
            for other in adjacency[current]:
                if other in unseen:
                    unseen.remove(other)
                    stack.append(other)
                    ids.append(other)
        result.append(ids)
    return result

if Path(bpy.data.filepath).resolve() != MODEL.resolve():
    raise RuntimeError("Unexpected model loaded: " + bpy.data.filepath)
model_sha = sha(MODEL)
baseline_sha = sha(BASELINE)
if model_sha != EXPECTED_MODEL_SHA:
    raise RuntimeError("R03 SHA mismatch: " + model_sha)
if baseline_sha != EXPECTED_BASELINE_SHA:
    raise RuntimeError("R02 baseline SHA mismatch: " + baseline_sha)

asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
parts = [o for o in asset.all_objects if o.type in {"MESH", "CURVE", "FONT"}]
if len(parts) != 147:
    raise RuntimeError("Unexpected asset part count: " + str(len(parts)))

result = {}
for name in CHEVRONS:
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise RuntimeError("Missing corrected chevron object: " + name)
    comps = components(obj.data)
    y_centers = set()
    z_centers = []
    for ids in comps:
        pts = [obj.matrix_world @ obj.data.vertices[i].co for i in ids]
        y_centers.add(round(sum(p.y for p in pts) / len(pts), 5))
        z_centers.append(round(sum(p.z for p in pts) / len(pts), 5))
    unique_z = sorted(set(z_centers))
    if len(comps) != 42 or len(y_centers) != 7 or len(unique_z) != 6:
        raise RuntimeError(f"{name}: unexpected topology {len(comps)} components, {len(y_centers)} columns, {len(unique_z)} arm levels")
    result[name] = {
        "components": len(comps),
        "glyphs": len(comps) // 2,
        "columns": len(y_centers),
        "rows": len(unique_z) // 2,
        "vertices": len(obj.data.vertices),
        "polygons": len(obj.data.polygons),
        "dimensions_world_m": [round(float(v), 6) for v in obj.dimensions]
    }

for name in REMOVED:
    if bpy.data.objects.get(name) is not None:
        raise RuntimeError("Unsupported circular-dot grille remains: " + name)

print("P06C_R03_VERIFY=" + json.dumps({
    "status": "PASS",
    "model_sha256": model_sha,
    "baseline_sha256": baseline_sha,
    "asset_parts": len(parts),
    "chevrons": result,
    "unsupported_dot_grilles_absent": True,
    "render_performed": False
}, ensure_ascii=False))
