from pathlib import Path
import bpy, hashlib, json
from mathutils import Vector

BASE = Path("D:/software/blender/projects/T38_r4c3_canopy_roof_expanded.blend")
OUT = BASE.parent / "renders" / "V01"
EXPECTED = "cc7db6f910c72f9a3dd95280bf78ac79ab253e0387c840d002e82270088106c1"
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
if Path(bpy.data.filepath).resolve() != BASE.resolve() or sha(BASE) != EXPECTED:
    raise RuntimeError("Unexpected input model or hash")
s = bpy.context.scene
if len(s.objects) != 784 or sum(o.type == "MESH" for o in s.objects) != 745:
    raise RuntimeError("Unexpected scene inventory")
OUT.mkdir(parents=True, exist_ok=True)

# All changes below are in memory only. Never save the Blend.
# Retain original mesh visibility and use a consistent daylight review rig.
hidden_meshes = [o.name for o in s.objects if o.type == "MESH" and o.hide_render]
for o in s.objects:
    if o.type == "LIGHT":
        o.hide_render = True
world = bpy.data.worlds.new("V01_Daylight")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.70, 0.80, 1.0, 1.0)
bg.inputs["Strength"].default_value = 0.55
s.world = world
sun_data = bpy.data.lights.new("V01_Sun", "SUN")
sun_data.energy = 2.5
sun_data.angle = 0.08
sun = bpy.data.objects.new("V01_Sun", sun_data)
s.collection.objects.link(sun)
sun.rotation_euler = Vector((0.5, 0.65, -1.0)).to_track_quat("-Z", "Y").to_euler()
camera_data = bpy.data.cameras.new("V01_Camera")
camera = bpy.data.objects.new("V01_Camera", camera_data)
s.collection.objects.link(camera)
s.camera = camera
camera_data.clip_start = 0.1
camera_data.clip_end = 300
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.samples = 8
s.cycles.use_denoising = True
s.render.threads_mode = "FIXED"
s.render.threads = 4
s.render.resolution_x = 1200
s.render.resolution_y = 720
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.film_transparent = False
s.render.use_border = False
s.render.use_compositing = False
s.view_settings.view_transform = "AgX"
s.view_settings.exposure = 0
s.view_settings.gamma = 1
# Front/rear are coordinate directions only, not verified entrance/exit.
views = [
    ("01_front_Y_negative", (-2.5,-52,3.8), (-2.5,0,3.0), "PERSP", 31),
    ("02_reverse_Y_positive", (-2.5,52,3.8), (-2.5,0,3.0), "PERSP", 31),
    ("03_side_X_positive", (58,-4,8), (-2.5,-4,3), "ORTHO", 60),
    ("04_oblique_overview", (43,-58,34), (-2.5,-3,2.0), "ORTHO", 80),
    ("05_reference_lane", (4,-23,3.2), (0,-3,2.0), "PERSP", 39),
]
results = []
for name, position, target, mode, framing in views:
    p = OUT / (name + ".png")
    camera.location = position
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z","Y").to_euler()
    camera_data.type = mode
    if mode == "ORTHO":
        camera_data.ortho_scale = framing
    else:
        camera_data.lens = framing
    s.render.filepath = str(p)
    print("V01 START", name, flush=True)
    bpy.ops.render.render(write_still=True)
    if not p.is_file() or p.stat().st_size < 1000:
        raise RuntimeError("Missing or empty render: " + str(p))
    with p.open("rb") as f:
        if f.read(8) != bytes((137,80,78,71,13,10,26,10)):
            raise RuntimeError("Invalid PNG: " + str(p))
    item = {"file": str(p), "bytes": p.stat().st_size, "sha256": sha(p),
            "camera_position": position, "camera_target": target}
    results.append(item)
    print("V01 OUTPUT", json.dumps(item), flush=True)
if sha(BASE) != EXPECTED:
    raise RuntimeError("Baseline changed unexpectedly")
print("V01_RESULT", json.dumps({"baseline_sha256": sha(BASE), "baseline_unchanged": True,
    "engine": "CYCLES", "device": "CPU", "samples": 8, "resolution": [1200,720],
    "hidden_meshes_in_input": hidden_meshes, "renders": results}), flush=True)
