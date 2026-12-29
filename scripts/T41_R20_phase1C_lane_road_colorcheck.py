# T41 R20 Phase 1C: high-contrast lane/road diagnostic.
# Object colors are temporary display overrides; no material or Blend save.
import bpy, os, json, hashlib, math

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_white_terminal_detail_r18.blend")
OUT = os.path.join(ROOT, "renders", "T41_r20_audit", "02_lane_road_colorcheck.png")
REPORT = os.path.join(ROOT, "reports", "T41_R20_phase1C_lane_road_colorcheck.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

bpy.ops.wm.open_mainfile(filepath=MODEL)
scene = bpy.context.scene
source_hash = sha256(MODEL)
lane_prefixes = tuple("lane_%02d__" % i for i in range(1, 11))
marking_tokens = (
    "__dash__", "__arrow__", "__arrowhead__", "__speed_chevron__",
    "__flex_post__", "__reflector__", "__speed_limit__"
)

allowed = set()
for obj in scene.objects:
    name = obj.name.lower()
    if name.startswith("road__"):
        allowed.add(obj.name)
    elif name.startswith(lane_prefixes) and any(t in name for t in marking_tokens):
        allowed.add(obj.name)

previous_hide = {o.name: o.hide_render for o in scene.objects}
previous_color = {o.name: tuple(o.color) for o in scene.objects}
for obj in scene.objects:
    obj.hide_render = obj.name not in allowed

# Diagnostic palette only; does not change material datablocks.
for obj in scene.objects:
    if obj.name not in allowed:
        continue
    n = obj.name.lower()
    if "road_surface" in n:
        obj.color = (0.13, 0.15, 0.17, 1.0)
    elif "__slab__" in n:
        obj.color = (0.23, 0.25, 0.27, 1.0)
    elif "__joint__" in n:
        obj.color = (0.48, 0.50, 0.52, 1.0)
    elif "__edge_line__" in n:
        obj.color = (0.95, 0.95, 0.95, 1.0)
    elif "__centerline__" in n or "__highway_dash__" in n:
        obj.color = (1.0, 0.82, 0.05, 1.0)
    elif "__dash__" in n:
        obj.color = (0.95, 0.95, 0.95, 1.0)
    elif "__arrow__" in n or "__arrowhead__" in n:
        obj.color = (0.05, 0.9, 0.35, 1.0)
    elif "__speed_chevron__" in n:
        obj.color = (1.0, 0.25, 0.04, 1.0)
    elif "__flex_post__" in n or "__reflector__" in n or "__speed_limit__" in n:
        obj.color = (0.95, 0.55, 0.05, 1.0)
    elif "__guardrail__" in n or "__guardpost__" in n:
        obj.color = (0.1, 0.55, 0.95, 1.0)

cam_data = bpy.data.cameras.new("T41_R20_TEMP_COLORCHECK_CAMERA_DATA")
cam = bpy.data.objects.new("T41_R20_TEMP_COLORCHECK_CAMERA", cam_data)
scene.collection.objects.link(cam)
cam.location = (0.0, 5.0, 150.0)
cam.rotation_euler = (0.0, 0.0, math.pi / 2.0)
cam_data.type = "ORTHO"
cam_data.ortho_scale = 260.0
cam_data.clip_start = 0.1
cam_data.clip_end = 500.0
scene.camera = cam

scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "OBJECT"
scene.display.shading.show_shadows = False
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = "WORLD"
scene.display.shading.curvature_ridge_factor = 1.2
scene.display.shading.curvature_valley_factor = 1.0
scene.display.shading.background_type = "WORLD"
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.render.render(write_still=True)

# Restore in-memory state and exit without saving the Blend.
for obj in scene.objects:
    if obj.name in previous_hide:
        obj.hide_render = previous_hide[obj.name]
        obj.color = previous_color[obj.name]

result = {
    "batch": "T41_R20_PHASE1C_LANE_ROAD_COLORCHECK",
    "source_model": MODEL,
    "source_model_sha256": source_hash,
    "source_model_modified": False,
    "included_object_count": len(allowed),
    "render": {
        "path": OUT,
        "bytes": os.path.getsize(OUT),
        "sha256": sha256(OUT),
        "resolution": [1600, 900],
        "engine": "BLENDER_WORKBENCH",
        "palette": "temporary object colors; material data unchanged"
    },
    "colors": {
        "road_surface": "dark gray",
        "road_slabs": "medium gray",
        "joints": "light gray",
        "edge_line_and_lane_dash": "white",
        "centerline_and_highway_dash": "yellow",
        "arrows": "green",
        "speed_chevrons": "red-orange",
        "speed_limit_flex_posts_reflectors": "amber",
        "guardrail_and_guardposts": "blue"
    },
    "purpose": "High-contrast read-only visual audit of road surfaces, ten-lane markings and road transitions."
}
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("R20_PHASE1C_COLORCHECK_COMPLETE", json.dumps({
    "source_model_sha256": source_hash,
    "included_object_count": len(allowed),
    "render_path": OUT,
    "render_bytes": result["render"]["bytes"],
    "render_sha256": result["render"]["sha256"],
    "report": REPORT,
    "source_model_modified": False
}, ensure_ascii=False))
