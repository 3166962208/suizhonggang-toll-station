# Read-only topology audit for the front chevron vents and speaker perforation panels.
import bpy, json, hashlib
from pathlib import Path
from mathutils import Vector

MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend")
EXPECTED = "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c"
TARGETS = (
    "T41_R3_front_chevrons_upper",
    "T41_R3_front_chevrons_lower",
    "T41_R16_front_speaker_grille_upper",
    "T41_R16_front_speaker_grille_lower",
    "T41_R5_front_fascia",
)

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def vec(values):
    return [round(float(v), 6) for v in values]

if Path(bpy.data.filepath).resolve() != MODEL.resolve():
    raise RuntimeError("Unexpected Blend loaded: " + bpy.data.filepath)
if sha(MODEL) != EXPECTED:
    raise RuntimeError("R02 hash mismatch")

for name in TARGETS:
    obj = bpy.data.objects[name]
    result = {
        "name": name,
        "type": obj.type,
        "parent": obj.parent.name if obj.parent else None,
        "location": vec(obj.location),
        "matrix_world_translation": vec(obj.matrix_world.translation),
        "rotation_degrees": vec([v * 57.2957795 for v in obj.matrix_world.to_euler()]),
        "dimensions": vec(obj.dimensions),
        "hide_render": obj.hide_render,
        "hide_viewport": obj.hide_viewport
    }
    if obj.type == "MESH":
        mesh = obj.data
        adjacency = [[] for _ in mesh.vertices]
        for edge in mesh.edges:
            a, b = edge.vertices
            adjacency[a].append(b)
            adjacency[b].append(a)
        unseen = set(range(len(mesh.vertices)))
        components = []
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
            points = [obj.matrix_world @ mesh.vertices[i].co for i in ids]
            mins = [min(p[k] for p in points) for k in range(3)]
            maxs = [max(p[k] for p in points) for k in range(3)]
            components.append({
                "vertices": len(ids),
                "bbox_min": vec(mins),
                "bbox_max": vec(maxs),
                "center": vec([(mins[k] + maxs[k]) / 2 for k in range(3)])
            })
        result["vertices"] = len(mesh.vertices)
        result["edges"] = len(mesh.edges)
        result["polygons"] = len(mesh.polygons)
        result["connected_components"] = len(components)
        result["components"] = sorted(components, key=lambda x: (x["center"][2], x["center"][1]))
    print("P06C_TOPOLOGY=" + json.dumps(result, ensure_ascii=False))
print("P06C_TOPOLOGY_RESULT=" + json.dumps({"model_sha256": sha(MODEL)}, ensure_ascii=False))
