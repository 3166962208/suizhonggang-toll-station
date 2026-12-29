import bpy
import os
import sys
import json
import time

ROOT = r"D:\software\blender\projects"
EXPECTED_MODEL = "T41_white_terminal_standalone_A01_r06.blend"

args = sys.argv[sys.argv.index("--") + 1:]
camera_name, slug, width, height, samples = args[0], args[1], int(args[2]), int(args[3]), int(args[4])

assert os.path.basename(bpy.data.filepath) == EXPECTED_MODEL, bpy.data.filepath
assert bpy.data.objects.get(camera_name) is not None
assert bpy.data.objects[camera_name].type == "CAMERA"

scene = bpy.context.scene
scene.camera = bpy.data.objects[camera_name]
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.render.resolution_x = width
scene.render.resolution_y = height
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.compression = 18
scene.render.filepath = os.path.join(ROOT, "renders", "T41_A01", slug + ".png")
os.makedirs(os.path.dirname(scene.render.filepath), exist_ok=True)

started = time.time()
print("A01_RENDER_START", json.dumps({
    "model": bpy.data.filepath,
    "camera": camera_name,
    "path": scene.render.filepath,
    "resolution": [width, height],
    "samples": samples,
    "device": "GPU",
    "engine": "CYCLES",
}, ensure_ascii=False), flush=True)

bpy.ops.render.render(write_still=True)

print("A01_RENDER_DONE", json.dumps({
    "camera": camera_name,
    "path": scene.render.filepath,
    "bytes": os.path.getsize(scene.render.filepath),
    "elapsed_seconds": round(time.time() - started, 2),
    "engine": scene.render.engine,
    "samples": scene.cycles.samples,
    "resolution": [width, height],
}, ensure_ascii=False), flush=True)
