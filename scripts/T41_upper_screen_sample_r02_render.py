import bpy
import os
import sys
import json
import time
import hashlib

ROOT = r"D:\software\blender\projects"
EXPECTED_MODEL = "T41_upper_screen_sample_r02.blend"
args = sys.argv[sys.argv.index("--") + 1:]
camera_name, slug, width, height, samples = args[0], args[1], int(args[2]), int(args[3]), int(args[4])

assert os.path.basename(bpy.data.filepath) == EXPECTED_MODEL, bpy.data.filepath
camera = bpy.data.objects.get(camera_name)
assert camera is not None and camera.type == "CAMERA", camera_name

scene = bpy.context.scene
scene.camera = camera
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.render.resolution_x = width
scene.render.resolution_y = height
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.compression = 15
scene.render.filepath = os.path.join(ROOT, "renders", "T41_upper_screen_sample_r01", slug + ".png")
os.makedirs(os.path.dirname(scene.render.filepath), exist_ok=True)

started = time.time()
print("SCREEN_SAMPLE_RENDER_START", json.dumps({
    "model": bpy.data.filepath,
    "camera": camera_name,
    "output": scene.render.filepath,
    "resolution": [width, height],
    "samples": samples,
    "engine": "CYCLES",
    "device": "GPU",
}, ensure_ascii=False), flush=True)

bpy.ops.render.render(write_still=True)

h = hashlib.sha256()
with open(scene.render.filepath, "rb") as f:
    for block in iter(lambda: f.read(1024 * 1024), b""):
        h.update(block)
print("SCREEN_SAMPLE_RENDER_DONE", json.dumps({
    "camera": camera_name,
    "output": scene.render.filepath,
    "bytes": os.path.getsize(scene.render.filepath),
    "sha256": h.hexdigest(),
    "elapsed_seconds": round(time.time() - started, 2),
    "resolution": [width, height],
    "samples": samples,
}, ensure_ascii=False), flush=True)
