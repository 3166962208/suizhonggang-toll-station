# T41 R20 Phase 1B: isolated top-down road/lane preview.
# Render-only: source Blend is never saved or modified on disk.
import bpy, os, json, hashlib, math
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_white_terminal_detail_r18.blend")
OUT = os.path.join(ROOT, "renders", "T41_r20_audit", "01_lane_road_topdown.png")
REPORT = os.path.join(ROOT, "reports", "T41_R20_phase1B_lane_road_preview.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

bpy.ops.wm.open_mainfile(filepath=MODEL)
scene = bpy.context.scene
source_hash = sha256(MODEL)

lane_marking_suffixes = (
    "__dash__", "__arrow__", "__arrowhead__", "__speed_chevron__",
    "__flex_post__", "__reflector__", "__speed_limit__"
)
allowed = set()
for obj in scene.objects:
    name = obj.name.lower()
    if name.startswith("road__"):
        allowed.add(obj.name)
    elif name.startswith(tuple("lane_%02d__" % i for i in range(1, 11))) and any(
        token in name for token in lane_marking_suffixes
    ):
        allowed.add(obj.name)

# Keep the preview strictly limited to road geometry and lane markings.
previous_hide = {obj.name: obj.hide_render for obj in scene.objects}
for obj in scene.objects:
    obj.hide_render = obj.name not in allowed

cam_data = bpy.data.cameras.new("T41_R20_TEMP_TOPDOWN_CAMERA_DATA")
cam = bpy.data.objects.new("T41_R20_TEMP_TOPDOWN_CAMERA", cam_data)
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
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = "WORLD"
scene.display.shading.curvature_ridge_factor = 1.35
scene.display.shading.curvature_valley_factor = 1.15
scene.display.shading.background_type = "WORLD"
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.render.render(write_still=True)

# Restore in-memory flags; no Blend save occurs.
for obj in scene.objects:
    if obj.name in previous_hide:
        obj.hide_render = previous_hide[obj.name]

result = {
    "batch": "T41_R20_PHASE1B_LANE_ROAD_TOPDOWN_PREVIEW",
    "source_model": MODEL,
    "source_model_sha256": source_hash,
    "source_model_modified": False,
    "included_object_count": len(allowed),
    "included_object_names": sorted(allowed),
    "render": {
        "path": OUT,
        "bytes": os.path.getsize(OUT),
        "sha256": sha256(OUT),
        "resolution": [1600, 900],
        "engine": "BLENDER_WORKBENCH",
        "camera": "temporary orthographic top-down, rotated to place road length on image horizontal axis"
    },
    "excluded_scope": ["islands", "booths", "canopy", "vehicles", "robot", "overhead equipment"],
    "purpose": "Read-only visual audit of road surfaces, lane separators and painted lane markings."
}
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("R20_PHASE1B_TOPDOWN_RENDER_COMPLETE", json.dumps({
    "source_model_sha256": source_hash,
    "included_object_count": len(allowed),
    "render_path": OUT,
    "render_bytes": result["render"]["bytes"],
    "render_sha256": result["render"]["sha256"],
    "report": REPORT,
    "source_model_modified": False
}, ensure_ascii=False))
