import bpy
import bmesh
import json
import os
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_white_terminal_standalone_A01_r06.blend")
OUT = os.path.join(ROOT, "reports", "T41_A01_fit_audit_r06.json")

TARGETS = [
    "T41_WHITE_01_cabinet_shell",
    "T41_WHITE_01_top_white_cap",
    "T41_WHITE_01_black_base",
    "T41_R5_front_fascia",
    "T41_R5_front_fascia_trim",
    "T41_R5_rear_frame",
    "T41_R5_rear_upper_door",
    "T41_R5_rear_lower_door",
    "T41_R5_marking_panel",
    "T41_R5_service_door_frame",
    "T41_R5_service_dark_door",
]

def rounded(values):
    return [round(float(v), 6) for v in values]

def world_bounds(obj):
    points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return {
        "min": rounded([min(p[i] for p in points) for i in range(3)]),
        "max": rounded([max(p[i] for p in points) for i in range(3)]),
        "center": rounded([(min(p[i] for p in points) + max(p[i] for p in points)) / 2 for i in range(3)]),
    }

def outside_delta(bounds, shell_bounds):
    result = {}
    for axis, name in enumerate(("x", "y", "z")):
        result[name] = {
            "below_shell_m": round(max(0.0, shell_bounds["min"][axis] - bounds["min"][axis]), 6),
            "above_shell_m": round(max(0.0, bounds["max"][axis] - shell_bounds["max"][axis]), 6),
        }
    return result

assert bpy.data.filepath.lower() == MODEL.lower(), bpy.data.filepath
asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
assert asset is not None
shell = bpy.data.objects.get("T41_WHITE_01_cabinet_shell")
assert shell is not None and shell.type == "MESH"

sb = world_bounds(shell)
parts = []
for name in TARGETS:
    obj = bpy.data.objects.get(name)
    if obj is None:
        parts.append({"name": name, "missing": True})
        continue
    mats = [m.name if m else None for m in obj.data.materials] if obj.type == "MESH" else []
    mods = []
    for mod in obj.modifiers:
        item = {"type": mod.type, "name": mod.name}
        if mod.type == "BEVEL":
            item.update({"width_m": round(float(mod.width), 6), "segments": int(mod.segments), "limit_method": mod.limit_method})
        mods.append(item)
    parts.append({
        "name": name,
        "type": obj.type,
        "parent": obj.parent.name if obj.parent else None,
        "world_bounds": world_bounds(obj),
        "outside_shell_aabb": outside_delta(world_bounds(obj), sb),
        "materials": mats,
        "modifiers": mods,
        "polygons": len(obj.data.polygons) if obj.type == "MESH" else None,
    })

bm = bmesh.new()
bm.from_mesh(shell.data)
non_manifold_edges = sum(1 for edge in bm.edges if not edge.is_manifold)
boundary_edges = sum(1 for edge in bm.edges if edge.is_boundary)
wire_edges = sum(1 for edge in bm.edges if edge.is_wire)
bm.free()

bevel = next((m for m in shell.modifiers if m.type == "BEVEL"), None)
weighted = next((m for m in shell.modifiers if m.type == "WEIGHTED_NORMAL"), None)
material = shell.data.materials[0] if shell.data.materials else None
material_info = {"name": material.name if material else None}
if material and material.use_nodes and material.node_tree:
    nodes = []
    for node in material.node_tree.nodes:
        item = {"type": node.type, "name": node.name}
        if node.type == "BSDF_PRINCIPLED":
            def val(key):
                socket = node.inputs.get(key)
                if socket is None:
                    return None
                value = socket.default_value
                try:
                    return rounded(value)
                except TypeError:
                    try:
                        return round(float(value), 6)
                    except (TypeError, ValueError):
                        return str(value)
            item["base_color"] = val("Base Color")
            item["metallic"] = val("Metallic")
            item["roughness"] = val("Roughness")
            item["ior"] = val("IOR")
            item["coat_weight"] = val("Coat Weight")
            item["coat_roughness"] = val("Coat Roughness")
        if node.type == "TEX_IMAGE":
            item["image"] = node.image.filepath if node.image else None
        nodes.append(item)
    material_info["nodes"] = nodes

scene = bpy.context.scene
result = {
    "status": "PASS_READ_ONLY_A01_FIT_AUDIT",
    "model": MODEL,
    "asset_collection_objects": len(asset.objects),
    "target_shell": {
        "name": shell.name,
        "dimensions_local_m": rounded(shell.dimensions),
        "world_bounds": sb,
        "mesh_vertices": len(shell.data.vertices),
        "mesh_polygons": len(shell.data.polygons),
        "non_manifold_edges": non_manifold_edges,
        "boundary_edges": boundary_edges,
        "wire_edges": wire_edges,
        "bevel": {
            "width_m": round(float(bevel.width), 6) if bevel else None,
            "segments": int(bevel.segments) if bevel else None,
            "limit_method": bevel.limit_method if bevel else None,
        },
        "weighted_normals": bool(weighted) if weighted else False,
        "material": material_info,
    },
    "assembly_parts": parts,
    "render": {
        "engine": scene.render.engine,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "samples": getattr(scene.cycles, "samples", None),
        "device": getattr(scene.cycles, "device", None),
        "denoising": getattr(scene.cycles, "use_denoising", None),
        "camera": scene.camera.name if scene.camera else None,
    },
    "scope": {
        "read_only": True,
        "internal_parts_created": False,
        "A02_started": False,
    },
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as handle:
    json.dump(result, handle, ensure_ascii=False, indent=2)
print("A01_FIT_AUDIT", json.dumps({
    "status": result["status"],
    "asset_collection_objects": result["asset_collection_objects"],
    "shell_bounds": sb,
    "non_manifold_edges": non_manifold_edges,
    "boundary_edges": boundary_edges,
    "bevel": result["target_shell"]["bevel"],
    "parts": [{"name": p["name"], "bounds": p.get("world_bounds"), "outside": p.get("outside_shell_aabb")} for p in parts],
    "report": OUT,
}, ensure_ascii=False))
