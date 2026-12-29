# T41 R21 Phase 6: read-only PBR material and lighting audit for lane_05.
# Opens R18 and writes a JSON report only; never modifies or saves the Blend.
import bpy, os, json, hashlib, re
from collections import defaultdict
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_white_terminal_detail_r18.blend")
OUT = os.path.join(ROOT, "reports", "T41_R21_phase6_lane05_material_lighting_audit.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def val(v):
    try:
        if hasattr(v, "__len__") and not isinstance(v, str):
            return [round(float(x), 5) for x in v]
        return round(float(v), 5)
    except Exception:
        return str(v)

def socket_value(node, name):
    s = node.inputs.get(name)
    if not s:
        return None
    try:
        return val(s.default_value)
    except Exception:
        return None

bpy.ops.wm.open_mainfile(filepath=MODEL)
source_hash = sha256(MODEL)
scene = bpy.context.scene
robot_collection = bpy.data.collections.get("T41_WHITE_TERMINAL")
rig_collection = bpy.data.collections.get("T41_R11_RENDER_RIG")

groups = {
    "robot": list(robot_collection.objects) if robot_collection else [
        o for o in scene.objects if "T41_WHITE" in o.name.upper()
    ],
    "vehicle_01": [o for o in scene.objects if o.name.lower().startswith("vehicle_01__")],
    "island_04_05": [o for o in scene.objects if o.name.lower().startswith(("island_04__", "island_05__"))],
    "lane_05": [o for o in scene.objects if o.name.lower().startswith("lane_05__")],
    "road": [o for o in scene.objects if o.name.lower().startswith("road__")],
    "canopy": [o for o in scene.objects if o.name.lower().startswith("canopy__")]
}
material_usage = defaultdict(lambda: defaultdict(list))
for group_name, members in groups.items():
    for obj in members:
        if not getattr(obj.data, "materials", None):
            continue
        for mat in obj.data.materials:
            if mat:
                material_usage[mat.name][group_name].append(obj.name)

materials = []
for mat_name in sorted(material_usage.keys()):
    mat = bpy.data.materials.get(mat_name)
    item = {
        "name": mat_name,
        "users_by_group": {g: len(v) for g, v in material_usage[mat_name].items()},
        "total_target_object_slots": sum(len(v) for v in material_usage[mat_name].values()),
        "use_nodes": bool(mat and mat.use_nodes),
        "blend_method": getattr(mat, "surface_render_method", None) or getattr(mat, "blend_method", None),
        "diffuse_color": val(mat.diffuse_color) if mat else None,
        "nodes": [],
        "links": []
    }
    if mat and mat.use_nodes and mat.node_tree:
        for node in mat.node_tree.nodes:
            nd = {"name": node.name, "type": node.type, "label": node.label}
            if node.type == "BSDF_PRINCIPLED":
                nd["principled"] = {
                    "base_color": socket_value(node, "Base Color"),
                    "metallic": socket_value(node, "Metallic"),
                    "roughness": socket_value(node, "Roughness"),
                    "ior": socket_value(node, "IOR"),
                    "alpha": socket_value(node, "Alpha"),
                    "transmission": socket_value(node, "Transmission"),
                    "coat_weight": socket_value(node, "Coat Weight"),
                    "coat_roughness": socket_value(node, "Coat Roughness"),
                    "specular_ior_level": socket_value(node, "Specular IOR Level"),
                    "emission_color": socket_value(node, "Emission Color"),
                    "emission_strength": socket_value(node, "Emission Strength")
                }
            elif node.type == "TEX_IMAGE":
                nd["image"] = node.image.name if node.image else None
                nd["image_size"] = list(node.image.size) if node.image else None
                nd["colorspace"] = node.image.colorspace_settings.name if node.image else None
                nd["interpolation"] = node.interpolation
                nd["extension"] = node.extension
            item["nodes"].append(nd)
        item["links"] = [
            {
                "from_node": link.from_node.name,
                "from_socket": link.from_socket.name,
                "to_node": link.to_node.name,
                "to_socket": link.to_socket.name
            } for link in mat.node_tree.links
        ]
    materials.append(item)

lights = []
for obj in scene.objects:
    if obj.type != "LIGHT":
        continue
    d = obj.data
    lights.append({
        "name": obj.name,
        "type": d.type,
        "location": [round(float(v), 5) for v in obj.matrix_world.translation],
        "rotation_deg": [round(float(v) * 57.295779513, 3) for v in obj.matrix_world.to_euler()],
        "energy": round(float(d.energy), 5),
        "color": val(d.color),
        "use_shadow": bool(d.use_shadow),
        "shape": getattr(d, "shape", None),
        "size": round(float(getattr(d, "size", 0.0)), 5),
        "size_y": round(float(getattr(d, "size_y", 0.0)), 5),
        "angle": round(float(getattr(d, "angle", 0.0)), 5),
        "collections": sorted(c.name for c in obj.users_collection),
        "hide_render": bool(obj.hide_render)
    })

world = None
if scene.world:
    world = {
        "name": scene.world.name,
        "color": val(scene.world.color),
        "use_nodes": bool(scene.world.use_nodes),
        "nodes": [],
        "links": []
    }
    if scene.world.use_nodes and scene.world.node_tree:
        for node in scene.world.node_tree.nodes:
            nd = {"name": node.name, "type": node.type}
            if node.type == "BACKGROUND":
                nd["color"] = socket_value(node, "Color")
                nd["strength"] = socket_value(node, "Strength")
            elif node.type == "TEX_ENVIRONMENT":
                nd["image"] = node.image.name if node.image else None
                nd["image_size"] = list(node.image.size) if node.image else None
            world["nodes"].append(nd)
        world["links"] = [
            {"from_node": l.from_node.name, "from_socket": l.from_socket.name,
             "to_node": l.to_node.name, "to_socket": l.to_socket.name}
            for l in scene.world.node_tree.links
        ]

result = {
    "batch": "T41_R21_PHASE6_LANE05_MATERIAL_LIGHTING_READ_ONLY_AUDIT",
    "source_model": MODEL,
    "source_model_sha256": source_hash,
    "source_model_modified": False,
    "scene": {
        "render_engine": scene.render.engine,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "cycles_samples": scene.cycles.samples,
        "cycles_device": scene.cycles.device,
        "cycles_denoising": scene.cycles.use_denoising,
        "view_transform": scene.view_settings.view_transform,
        "look": scene.view_settings.look,
        "exposure": round(float(scene.view_settings.exposure), 5),
        "gamma": round(float(scene.view_settings.gamma), 5),
        "active_camera": scene.camera.name if scene.camera else None
    },
    "target_groups": {g: {"objects": len(v)} for g, v in groups.items()},
    "target_material_count": len(materials),
    "materials": materials,
    "lights": lights,
    "world": world,
    "notes": [
        "Read-only material and lighting inspection; no shader, light, render or object settings were changed.",
        "Material values are recorded from the current R18 source. Preview renders used temporary resolution/sample overrides.",
        "Physical 1:1 remains unaccepted."
    ]
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
summary = {
    "source_sha256": source_hash,
    "target_groups": result["target_groups"],
    "target_material_count": len(materials),
    "materials": [
        {
            "name": m["name"],
            "users_by_group": m["users_by_group"],
            "principled": [n.get("principled") for n in m["nodes"] if n["type"] == "BSDF_PRINCIPLED"],
            "image_textures": [n.get("image") for n in m["nodes"] if n["type"] == "TEX_IMAGE"]
        } for m in materials
    ],
    "lights": lights,
    "world": world,
    "report": OUT
}
print("R21_PHASE6_MATERIAL_LIGHT_AUDIT_COMPLETE", json.dumps(summary, ensure_ascii=False))
